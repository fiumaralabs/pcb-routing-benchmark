import {PackSolver2} from 'calculate-packing'
import {parts,raw,nets,rf,power,round,board,carrier,getPads,rectOf,dist,mst,rotate,localToWorld} from './board.mjs'
import fs from 'node:fs'
export const caps={'C1':['U3','42'],'C2':['U3','42'],'C3':['U3','43'],'C4':['U3','43'],'C5':['U3','42'],'C6':['U3','43'],'C7':['U3','42'],'C8':['U1','2'],'C9':['U1','6'],'C30':['U5','48'],'C31':['U5','10'],'C32':['U5','22'],'C33':['U5','36'],'C34':['U5','47'],'C43':['U8','8'],'C80':['U10','B1'],'C81':['U10','J4'],'C36':['U5','43'],'C37':['U5','43'],'C39':['U5','33']}
function pin(ref,num){return parts[ref].pads.find(p=>p.number===num)}
function weights(o,ref) {
 const w=[]
 function weight(pads){w.push({padIds:pads.map(p=>p.id),weight:1,ignoreWeakConnections:true})}
 for(const net of ['GND',...power])for(const pad of np[net])weight([pad])
 if(o.gnd&&ref==='U3') {
  if(typeof o.gnd==='number'){
   const thermal=np.GND.filter(p=>p.ref==='U3'&&+p.number>=89&&+p.number<=94)
   weight([...thermal,...np.GND.filter(p=>p.ref==='J20'&&!p.drill)])
   if(o.gnd===2||o.gnd===4) weight(np.GND.filter(p=>p.ref==='J20'&&!p.drill||p.ref==='U3'))
   if(o.gnd===3)weight(np.GND.filter(p=>p.ref==='J20'&&p.drill&&+p.number<15||p.ref==='U3'&&p.x<-7))
   if(o.gnd>=4)weight(np.GND.filter(p=>p.ref==='J20'&&([1,14,15,28,29,42,43,56].includes(+p.number)||(o.gnd>=6&&[5,8,11,34,41].includes(+p.number))||(o.gnd===7&&[21,27,45,49].includes(+p.number))||(o.gnd===8&&[21,49].includes(+p.number)))&&p.drill||p.ref==='U3'))
  }else weight(np.GND.filter(p=>p.ref==='J20'&&p.drill||p.ref==='U3'))
 }
 if(o.gndhost&&(ref==='U5'||ref==='host')) weight(np.GND.filter(p=>p.ref==='U5'&&(!(o.gndhost>=2)||p.number==='49')||p.ref==='U3'&&(o.gndhost!==3||p.x>5)))
 if((ref==='U5'||ref==='host')&&o.fast)for(const p of parts.U5.pads)if((o.fast===2?/GPIO|SIM|SPI/:o.fast===3?/SPI/:o.fast===4?/GPIO|SIM|SPI_(MISO|SCK|MOSI)|I2C/:o.fast===5?/GPIO|SIM|SPI_(MISO|SCK|MOSI)|I2C|UART/:o.fast===6?/GPIO|SIM|SPI_(MISO|SCK|MOSI)/:/GPIO|SIM/).test(p.net))weight([p])
 for(const [cap,ids] of Object.entries(caps)){
   const active=pin(cap,'1'), target=cap==='C9'&&o.outCap?pin('L1','2'):pin(...ids)
   if(active.net!==target.net)throw Error(cap)
   weight([active,target])
 }
 for(const net of power)weight(np[net].filter(p=>p.ref[0]==='U'||p.ref==='J20'))
 if(!o.sw&&(ref==='U1'||ref==='L1')) weight([pin('L1','2'),pin('U1','6')])
 if((ref==='U5'||ref==='host')&&o.isoPower) return w.filter(row=>row.padIds.length<=2||row.padIds.some(id=>id.startsWith('U3.44:')))
 if(o.local&&ref!=='U3'&&ref!=='U5') {
    const other=w.filter(row=>row.padIds.length<=2)
    if(ref==='gnss'&&o.bond===2)other.push({padIds:np.GND.filter(p=>p.ref==='J20'&&!p.drill||p.ref==='U10').map(p=>p.id),weight:1,ignoreWeakConnections:true})
    if(ref==='U10'&&o.bond)other.push({padIds:np.GND.filter(p=>p.ref==='J10'||p.ref==='U10').map(p=>p.id),weight:1,ignoreWeakConnections:true})
    if(ref==='U1'||ref.startsWith('buck'))other.push({padIds:np.VIN.filter(p=>p.ref==='U3'||p.ref==='U1'||p.ref==='J20').map(p=>p.id),weight:1,ignoreWeakConnections:true})
    return other
 }
 if(ref==='U10'&&o.isoPower) return w.filter(row=>row.padIds.length<=2)
 return w
}
const np=nets(Object.values(parts).flatMap(f=>f.pads))
const strategies=['minimum_sum_distance_to_network','minimum_sum_squared_distance_to_network','minimum_closest_sum_squared_distance','shortest_connection_along_outline']
const padMap=p=>({padId:p.id,networkId:p.net,type:'rect',offset:{x:p.x,y:p.y},size:p.rotation%180?{x:p.sy,y:p.sx}:{x:p.sx,y:p.sy}})
function court([x0,y0,x1,y1]){
 return {width:x1-x0,height:y1-y0,offsetFromCenter:{x:(x1+x0)/2,y:(y1+y0)/2}}
}
// Static rail sections are a placement-only view of the single edge connector.
function ring(edgeMargin,lower){
 return [0,1,2,3].map(i=>{
  const pads=parts.J20.pads.filter(p=>p.drill&&Math.floor((Number(p.number)-1)/14)===i).map(padMap)
  const cb=['x','y'].map(k=>[Math.min(...pads.map(p=>p.offset[k]-p.size[k]/2))-edgeMargin,Math.max(...pads.map(p=>p.offset[k]+p.size[k]/2))+edgeMargin])
  if(i===0&&lower)pads.push(...parts.J20.pads.filter(p=>!p.drill).map(padMap))
  return {...carrier,componentId:'J20#'+i,pads,isStatic:true,courtyard:court([cb[0][0],cb[1][0],cb[0][1],cb[1][1]])}
 })
}
const grids=JSON.parse(fs.readFileSync('grid.json'))
const packs={}
function groupComponents(name,ids,o,method){
 if(name==='gnss')method=o.gnssMethod??1
 const packInput={minGap:o.gap,packOrderStrategy:'largest_to_smallest',packFirst:ids,
  packPlacementStrategy:strategies[method],weightedConnections:weights({...o,local:true},ids[0]),
  components:ids.map(r=>makeInput(r,o))}
 const solver=new PackSolver2(packInput)
 solver.solve()
 if(solver.failed)throw Error(solver.activeSubSolver.error)
 const children=grids[ids.join(',')]??solver.packedComponents.map(({componentId,center,ccwRotationOffset})=>({componentId,center,ccwRotationOffset}))
 const rects=children.map(c=>{const t=makeInput(c.componentId,o).courtyard;return rectOf([t.offsetFromCenter.x-t.width/2,t.offsetFromCenter.y-t.height/2,t.offsetFromCenter.x+t.width/2,t.offsetFromCenter.y+t.height/2],c)})
 const [x0,x1,y0,y1]=['x','y'].flatMap(k=>{
   const dx=k==='x'?'w':'h'
   return [Math.min(...rects.map(r=>r[k]-r[dx]/2)),Math.max(...rects.map(r=>r[k]+r[dx]/2))]
 })
 const origin={x:(x0+x1)/2,y:(y0+y1)/2}
 const m=name==='filter'?(o.rfMargin??0):0
 const centered=children.map(c=>({...c,center:{x:c.center.x-origin.x,y:c.center.y-origin.y}}))
 const pads=getPads(centered).map(padMap)
 return {input:{componentId:name,courtyard:court([x0-origin.x,y0-origin.y-m,x1-origin.x,y1-origin.y+m]),pads},children:centered,packInput}
}
function ungroup(prefix){
 return prefix.flatMap(c=>{
  const group=packs[c.componentId]
  if(!group)return [c]
  return group.children.map(k=>({componentId:k.componentId,center:localToWorld(k.center.x,k.center.y,c),ccwRotationOffset:(c.ccwRotationOffset+k.ccwRotationOffset)%360}))
 })
}
function makeInput(ref,o){
 if(packs[ref])return packs[ref].input
 const f=parts[ref],box=f.court.slice()
 if(o.safeJ!==false&&ref.startsWith('J'))box[3]=Math.max(-box[1],box[3])
 if(ref==='U5'){box[0]-=o.hostLt??0;box[2]+=o.hostRt??0}
 if(ref==='U1')box[3]=Math.max(box[3],f.box[3])
 return {componentId:ref,pads:f.pads.map(padMap),courtyard:court(box)}
}
function stage(prefix,refs,o,{gap,method,boundary=false,margin=.5,obstacles=false}){
 const statics=prefix.slice(1).map(c=>({...makeInput(c.componentId,o),...c,isStatic:true}))
 const rails=ring(margin,o.useBottom??true)
 const wlimit=o.corners?15.85:15.00001,hlimit=o.corners?14.85:14.00001
 const packInput={minGap:gap,bounds:{minX:-wlimit,maxX:wlimit,minY:-hlimit,maxY:hlimit},
  packOrderStrategy:'largest_to_smallest',packFirst:refs,
  packPlacementStrategy:strategies[method],weightedConnections:weights(o,refs[0]),
  components:[...rails,...statics,...refs.map(r=>makeInput(r,o))]}
 if(boundary)packInput.boundaryOutline=[{x:-wlimit,y:-hlimit},{x:-wlimit,y:hlimit},{x:wlimit,y:hlimit},{x:wlimit,y:-hlimit}]
 if(obstacles)packInput.obstacles=statics.map(c=>{
    const {offsetFromCenter:t,width:wid,height:hei}=c.courtyard
    const {x,y,w,h}=rectOf([t.x-wid/2,t.y-hei/2,t.x+wid/2,t.y+hei/2],c)
    return {obstacleId:c.componentId,absoluteCenter:{x,y},width:w,height:h}
 })
 const solver=new PackSolver2(packInput)
 solver.MAX_ITERATIONS=2000000
 solver.solve()
 const out=solver.packedComponents.slice(statics.length+rails.length).map(({componentId,center,ccwRotationOffset})=>({componentId,center,ccwRotationOffset}))
 if(solver.failed&&o.debug)console.log('failed',solver.componentToPack.componentId,solver.activeSubSolver.error,solver.activeSubSolver.rejectedCandidates?.slice(0,5).map(x=>[x.optimalPosition,x.rotation,x.distance,x.gapDistance]))
 return {out,error:solver.failed?(solver.activeSubSolver?.error??solver.error??'pack failure'):null}
}
const defaultOrder='U3 U5 U8 J1 U10 J10 L4 L5 L6 J2 Y1 Y2 U1 L1 C2 C3 C8 C9 C40 C41 C42 C1 C4 C5 C6 C7 L3 C30 C22 C80 C81 C43 C31 C32 C33 C34 C35 FB2 C36 C37 C39 R21 R22 R23 R24 R25 R26 C23 C24 C25 C26 C27 C28 C29 Q1 R68 R69 R70 R71 R72 R73 R74 R75 R27 R30 R31 R32 R33 R34 C44 C45 R66 R67 R80 R81 R90 R91'.split(' ')
export function solve(o={}){
 o={gap:.025,initgap:2.2,initmethod:1,method:1,gnd:true,isoPower:true,...o}
 let todo=[...new Set([...(o.first?.split(' ')??[]),...defaultOrder])]
 for(const id in packs)delete packs[id]
 if(todo.length!==77)throw Error(todo.length)
 const definitions={}
 if(o.buck)definitions.buck=['L1','U1',...(o.buck===2?['C8','C9']:o.buck===3?['C9','C8']:o.buck===4?['C8']:[])]
 if(o.match)definitions.filter=['L4','L5','L6',...(o.match===2?['C40','C41','C42']:[])]
 if(o.bulk)definitions.bulk=['C4','C5','C6','C7']
 if(o.links)definitions.link=['R68','R69','R70','R71']
 if(o.host)definitions.host=['U5','Y2',...(o.host===2?['Y1']:[])]
 if(o.gnss)definitions.gnss=['U10','J10']
 for(const [name,ids] of Object.entries(definitions)){
  const g=groupComponents(name,ids,o,o.groupMethod??o.method)
  packs[name]=g
  todo=[...new Set(todo.map(r=>ids.includes(r)?name:r))]
 }
 const count=todo.length-2
 const prefix=[carrier],record=[]
 if(o.printG)console.log(packs.gnss?.children,packs.gnss?.input.courtyard,packs.buck?.children,packs.buck?.input.courtyard)
 const groups=[ [1,{gap:o.initgap,method:o.initmethod}], [1,{gap:o.hostgap??o.gap,method:o.hostmethod??o.method}], ...(o.local?Array.from({length:count},()=>[1,{gap:o.gap,method:o.method,boundary:o.boundary}]):[[count,{gap:o.gap,method:o.method,boundary:o.boundary}]])]
 for(let [n,opts] of groups){
  if(o.limit&&ungroup(prefix).length>=o.limit)break
  if(o.limit)n=Math.min(o.limit-prefix.length,n)
  const refs=todo.splice(0,n)
  if(o.alt?.[refs[0]])opts={...opts,...o.alt[refs[0]]}
  while(refs.length){
   let res
   const trials=[opts,{...opts,boundary:!opts.boundary},{...opts,method:(opts.method+1)%3},{...opts,gap:.002,method:0,obstacles:true},{...opts,gap:.001,method:2,boundary:true,obstacles:true}]
   for(const [idx,options] of trials.entries()){
    if(idx&&(!o.retry||prefix.length<3))break
    res=stage(prefix,idx?[refs[0]]:refs,o,options)
    record.push({options,ref:refs[0],count:res.out.length,error:res.error})
    if(res.out.length)break
   }
   if(!res.out.length)return {o,prefix:ungroup(prefix),record,failed:refs[0]}
   refs.splice(0,res.out.length)
   prefix.push(...res.out)
   if(res.error&&!o.retry)return {o,prefix:ungroup(prefix),record,failed:refs[0]}
  }
 }
 return {o,prefix:ungroup(prefix),record}
}
if(process.argv[1]?.endsWith('/place.mjs')){
 const sol=solve(JSON.parse(process.argv[2]||'{}'))
 if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify(sol,null,1))
 console.log(sol.prefix.map(({componentId,center,ccwRotationOffset})=>[componentId,round(center.x),round(center.y),ccwRotationOffset].join(' ')).join('\n'))
 console.log('placed',sol.prefix.length,'failed',sol.failed)
}
