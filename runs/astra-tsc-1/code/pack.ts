import {PackSolver2} from "calculate-packing"
import {design,parts,cpads,nets,isRF,short,placedPads,write,frame,dist,netByPin,box,rot,plus} from './board'
const id=(str)=>cpads.find(p=>p.id.split('#')[0]===str).id
const split=str=>str.trim().split(/\s+/)
function weights(variant){
  const weightedConnections=[]
  const ignore=(padIds)=>weightedConnections.push({padIds,ignoreWeakConnections:true,weight:1})
  // Ground and power planes should not dominate the packing distance.
  for(const name of ["GND","VIN","VDD_HOST_1V8"])for(const pid of nets[name])ignore([pid])
  const link=(sig)=> {
    const terms=split(sig)
    if(new Set(terms.map(t=>netByPin[t])).size!==1)throw Error(sig)
    ignore(terms.map(id))
  }
  for(const r of ['C1','C2','C3','C4','C5','C6','C7']) link(r+'.1 U3.42 U3.43')
  for(const [r,t] of Object.entries({
      C8:'U1.4',C9:'U1.6 L1.2',C30:'U5.47 U5.48',C31:'U5.10',C32:'U5.22',C33:'U5.36',C34:'U5.47',C43:'U8.8',C80:'U10.B1',C81:'U10.J4',
  })) link(r+'.1 '+t)
  link('U1.6 L1.2')
  if(variant.vin!==false)link('J20.6 J20.7 U3.42 U3.43')
  link('U1.2 J20.6 J20.7')
  for(const [a,b] of [['C36','43'],['C37','33'],['C39','43']]) link(a+'.1 U5.'+b)
  link('FB2.2 U5.43')
  // Bypass and shunt caps follow their dedicated IC or matching node.
  for(const [a,b] of [['C23','R21'],['C24','R22'],['C25','R23'],['C27','R24'],['C28','R25'],['C29','R26']]){
    link(a+'.1 '+b+'.2')
    const p=netByPin[a+'.1']
    ignore([id(b+'.2'),nets[p].find(x=>x.startsWith('J20'))])
  }
  link('C26.1 U3.14')
  if(variant.locSim) for(const r of ['R21','R22','R23','R24','R25','R26']) {
     const jp=nets[netByPin[r+'.2']].find(x=>x.startsWith('J20'))
     weightedConnections.splice(weightedConnections.findIndex(x=>x.padIds.includes(jp)),1)
     ignore([jp])
  }
  if(variant.deprioritize)for(const n of Object.keys(nets).filter(n=>new RegExp(variant.deprioritize).test(n)))for(const pid of nets[n])ignore([pid])
  if(variant.usb===false)for(const n of Object.keys(nets).filter(n=>n.includes('USB')))for(const pid of nets[n])ignore([pid])
  return weightedConnections
}
const defaultOrder=split('U3 U5 U8 U10 J1 L4 L5 L6 J2 J10 Y1 Y2 L1 U1 C8 C9 C2 C3 L3 C22 C30 C43 C1 C4 C5 C6 C7 FB2 C35 C36 C37 C39 C40 C41 C42 C31 C32 C33 C34 C80 C81 Q1 R21 R22 R23 R24 R25 R26 C26 R33 C44')
export function makeInput(variant){
 const components=Object.values(parts).map(f=>{
    const j=f.ref==='J20'
    const b=f.court
    const off=j?{x:0,y:0}:{x:b.x,y:b.y}
    const m=variant.margins?.[f.ref]??[0,0]
    return {componentId:f.ref,...(j?{isStatic:true,center:{x:0,y:0},ccwRotationOffset:0}:{
        courtyard:{width:b.w+2*m[0],height:b.h+2*m[1],offsetFromCenter:{x:0,y:0}},
        availableRotationDegrees:variant.rotations?.[f.ref]??[0,90,180,270]}),
      pads:f.pads.filter(p=>p.layers.includes('top')).map(p=>({padId:p.id,networkId:p.net,type:'rect',offset:{x:p.off.x-off.x,y:p.off.y-off.y},size:{x:p.box.w,y:p.box.h}}))}
 })
 return {components,minGap:variant.gap??.05,packPlacementStrategy:variant.strategy??'minimum_sum_distance_to_network',packOrderStrategy:'largest_to_smallest',
   packFirst:variant.order?split(variant.order):defaultOrder,weightedConnections:weights(variant)}
}
const area=c=>c.courtyard.width*c.courtyard.height
export const strat=['minimum_sum_distance_to_network','minimum_sum_squared_distance_to_network','minimum_closest_sum_squared_distance']
const rect=(x,y)=>[{x:-x,y:-y},{x:-x,y},{x,y},{x,y:-y}]
export const edgeObstacles=(gap,extra=0)=>{
 let rr=cpads.filter(p=>p.ref==='J20'&&p.drill)
 return [['x',1],['x',-1],['y',1],['y',-1]].map(([ax,d])=>{
   const grp=rr.filter(p=>p.off[ax]*d===frame[ax==='x'?'maxX':'maxY'])
   const get=(k,w)=>{
     const l=Math.min(...grp.map(p=>p.box[k]-p.box[w]/2)),h=Math.max(...grp.map(p=>p.box[k]+p.box[w]/2))
     return [(h+l)/2,h-l+2*(.501+extra-gap)]
   }
   const [x,width]=get('x','w'),[y,height]=get('y','h')
   return {obstacleId:'J20-'+ax+d,absoluteCenter:{x,y},width,height}
 })
}
export function run(input,v){
  const solver=new PackSolver2(input)
  solver.MAX_ITERATIONS=5000000
  let k=0
  while(!solver.solved&&!solver.failed){
    solver.step()
    if(k<solver.packedComponents.length){
       const pc=solver.packedComponents[k]
       if(v.verbose)console.log(k,pc.componentId,pc.ccwRotationOffset,pc.center.x.toFixed(4),pc.center.y.toFixed(4))
       k++
    }
  }
  if(solver.failed&&v.verbose) console.log('failed:',solver.componentToPack?.componentId,solver.error,solver.activeSubSolver?.error)
  if(solver.failed&&v.detail)console.log(solver.activeSubSolver?.rejectedCandidates?.slice(0,20))
  return solver
}
// Bottom-up group packing. Every group, including each member's rotation,
// comes from a PackSolver2 solve. Offsets below change coordinate frames only.
function groupPack(input,refs,v){
 const ci=input.components.filter(c=>refs.includes(c.componentId))
 const local={...input,components:ci,packFirst:refs,minGap:v.groupGap??input.minGap,packPlacementStrategy:strat[v.gs??0]}
 const sub=run(local,v)
 if(sub.failed)throw Error('failed local group: '+refs+' '+sub.activeSubSolver?.error)
 const pcs=sub.packedComponents
 const courts=pcs.map(c=>box({x:0,y:0,w:c.courtyard.width,h:c.courtyard.height},c.center,c.ccwRotationOffset))
 const minX=Math.min(...courts.map(c=>c.x-c.w/2)),maxX=Math.max(...courts.map(c=>c.x+c.w/2))
 const minY=Math.min(...courts.map(c=>c.y-c.h/2)),maxY=Math.max(...courts.map(c=>c.y+c.h/2))
 const shift={x:-(minX+maxX)/2,y:-(minY+maxY)/2}
 const group={componentId:refs[0],courtyard:{width:maxX-minX,height:maxY-minY,offsetFromCenter:{x:0,y:0}},
   availableRotationDegrees:v.groupRotations?.[refs[0]]??[0,90,180,270],
   pads:pcs.flatMap(c=>c.pads.map(p=>({padId:p.padId,type:'rect',networkId:p.networkId,offset:plus(p.absoluteCenter,shift),
      size:c.ccwRotationOffset%180?{x:p.size.y,y:p.size.x}:p.size})))}
 return {local,pcs,shift,group}
}
const pinRef=c=>({...c,courtyard:{width:.00001,height:.00001,offsetFromCenter:{x:0,y:0}}})
function unpack(solved,groups){
 const ungroup=[]
 for(const c of solved){
  const g=groups.find(g=>g.group.componentId===c.componentId)
  if(!g){ungroup.push(c);continue}
  for(const comp of g.pcs){
    const center=plus(c.center,rot(plus(comp.center,g.shift),c.ccwRotationOffset))
    const r=(c.ccwRotationOffset+comp.ccwRotationOffset)%360
    ungroup.push({...comp,center,ccwRotationOffset:r,pads:comp.pads.map(p=>({...p,absoluteCenter:plus(center,rot(p.offset,r))}))})
  }
 }
 return ungroup.map(c=>{
    const f=parts[c.componentId],b=f.court??{x:0,y:0}
    const center=plus(c.center,rot({x:-b.x,y:-b.y},c.ccwRotationOffset))
    return {...c,center,pads:c.pads.map(p=>({...p,offset:f.pads.find(q=>q.id===p.padId).off}))}
 })
}

function repackRefs(pcs){
 // Resume an earlier solve without repositioning any of its output.
 return pcs.map(c=>c.componentId==='J20'?pinRef(c):{...c,isStatic:true})
}
function releaseGroups(pcs,groups,v){
 const keep=[]
 for(const c of pcs){
   const g=groups.find(g=>g.group.componentId===c.componentId)
   if(!g){keep.push(c); continue}
   for(const comp of g.pcs){
     const center=plus(c.center,rot(plus(comp.center,g.shift),c.ccwRotationOffset))
     const r=(c.ccwRotationOffset+comp.ccwRotationOffset)%360
     keep.push({...comp,center,ccwRotationOffset:r,pads:comp.pads.map(p=>({...p,absoluteCenter:plus(center,rot(p.offset,r))}))})
   }
 }
 return keep
}
export function pack(v){
 let input=makeInput(v)
 const groups=(v.groups??[]).map(g=>groupPack(input,split(g),v))
 const members=groups.flatMap(g=>g.local.packFirst)
 input={...input,components:[...input.components.filter(c=>!members.includes(c.componentId)),...groups.map(g=>g.group)]}
 const first=input.components.filter(c=>['J20','U3'].includes(c.componentId))
 const initial={...input,components:first,minGap:v.g0??3.2,bounds:frame,packPlacementStrategy:strat[v.s0??1]}
 let solver=run(initial,v)
 if(solver.failed)return {failed:true,stopped:'U3',error:solver.error??solver.activeSubSolver?.error}
 if(v.firstOnly)return unpack(solver.packedComponents,groups)
 let done=releaseGroups(solver.packedComponents,groups,v)
 const inputs=[initial],raw=[solver.packedComponents]
 let iterations=solver.iterations
 const stages=v.stages??[{order:v.order}]
 let remain=input.components.filter(c=>!['J20','U3'].includes(c.componentId)).sort((a,b)=>area(b)-area(a))
 for(let i=0;i<stages.length;i++){
    const stage=stages[i]
    const b=stage.b??v.b??0,edge=stage.edge??v.edge??.35,gap=stage.gap??input.minGap
    const order=stage.order?split(stage.order):input.packFirst
    const dyn=i===stages.length-1&&!v.partial?remain:remain.filter(c=>order.includes(c.componentId))
    if(!dyn.length)continue
    remain=remain.filter(c=>!dyn.includes(c))
    const options={...input,components:[...repackRefs(done),...dyn],packFirst:order,minGap:gap,
       obstacles:edgeObstacles(gap,stage.extra??v.extra??0),bounds:{minX:-16.5+edge,maxX:16.5-edge,minY:-15.5+edge,maxY:15.5-edge},boundaryOutline:!b?undefined:b===1?rect(15.001,14.001):rect(16.51-edge,15.51-edge),
       packPlacementStrategy:strat[stage.s??v.s??0]}
    if(stage.deprioritize)options.weightedConnections=weights({...v,deprioritize:stage.deprioritize})
    solver=run(options,v)
    inputs.push(options)
    raw.push(solver.packedComponents)
    iterations+=solver.iterations
    done.push(...releaseGroups(solver.packedComponents.slice(done.length),groups,v))
    if(solver.failed) break
 }
 return {failed:solver.failed,error:solver.error??solver.activeSubSolver?.error,stopped:solver.componentToPack?.componentId,
   pack:unpack(done,[]), v,iterations,inputs,raw,groups}
}
if(import.meta.main) {
 const opts=JSON.parse(process.argv[2]??'{}')
 const out=pack({...opts,verbose:true})
 console.log(out.failed,out.stopped,out.error,out.iterations)
 if(out.pack){placedPads(out.pack);write('tmp/pack.json',out)}
}
