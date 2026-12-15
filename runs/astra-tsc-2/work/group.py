p='place.mjs'
s=open(p).read().replace("import {parts,raw,nets,rf,power,round,board,carrier,getPads,rectOf,dist,mst}","import {parts,raw,nets,rf,power,round,board,carrier,getPads,rectOf,dist,mst,rotate,localToWorld}")
s=s.replace("if(o.gndhost&&ref==='U5') weight(np.GND.filter(p=>p.ref==='U5'||p.ref==='U3'))", """if(o.gndhost&&ref==='U5') weight(np.GND.filter(p=>p.ref==='U5'&&(o.gndhost!==2||p.number==='49')||p.ref==='U3'))
 if(ref==='U5'&&o.fast)for(const p of parts.U5.pads)if(/GPIO|SIM/.test(p.net))weight([p])""")
s=s.replace("if(ref==='U1'||ref==='L1') weight([pin('L1','2'),pin('U1','6')])", """if(ref==='U1'||ref==='L1') weight([pin('L1','2'),pin('U1','6')])""")
s=s.replace("if(ref==='U1')other", "if(ref==='U1'||ref.startsWith('buck'))other")
s=s.replace("function makeInput(ref,o){", """const packs={}
function groupComponents(name,ids,o,method){
 const packInput={minGap:o.gap,packOrderStrategy:'largest_to_smallest',packFirst:ids,
  packPlacementStrategy:strategies[method],weightedConnections:weights({...o,local:true},ids[0]),
  components:ids.map(r=>makeInput(r,o))}
 const solver=new PackSolver2(packInput)
 solver.solve()
 if(solver.failed)throw Error(solver.activeSubSolver.error)
 const children=solver.packedComponents.map(({componentId,center,ccwRotationOffset})=>({componentId,center,ccwRotationOffset}))
 const rects=children.map(c=>rectOf(parts[c.componentId].court,c))
 const [x0,x1,y0,y1]=['x','y'].flatMap(k=>{
   const dx=k==='x'?'w':'h'
   return [Math.min(...rects.map(r=>r[k]-r[dx]/2)),Math.max(...rects.map(r=>r[k]+r[dx]/2))]
 })
 const origin={x:(x0+x1)/2,y:(y0+y1)/2}
 const centered=children.map(c=>({...c,center:{x:c.center.x-origin.x,y:c.center.y-origin.y}}))
 const pads=getPads(centered).map(padMap)
 return {input:{componentId:name,courtyard:court([x0-origin.x,y0-origin.y,x1-origin.x,y1-origin.y]),pads},children:centered,packInput}
}
function ungroup(prefix){
 return prefix.flatMap(c=>{
  const group=packs[c.componentId]
  if(!group)return [c]
  return group.children.map(k=>({componentId:k.componentId,center:localToWorld(k.center.x,k.center.y,c),ccwRotationOffset:(c.ccwRotationOffset+k.ccwRotationOffset)%360}))
 })
}
function makeInput(ref,o){
 if(packs[ref])return packs[ref].input""")
s=s.replace("const {x,y,w,h}=rectOf(parts[c.componentId].court,c)", """const {offsetFromCenter:t,width:wid,height:hei}=c.courtyard
    const {x,y,w,h}=rectOf([t.x-wid/2,t.y-hei/2,t.x+wid/2,t.y+hei/2],c)""")
s=s.replace('if(todo.length!==77)throw Error(todo.length)', """for(const id in packs)delete packs[id]
 if(todo.length!==77)throw Error(todo.length)
 const definitions={}
 if(o.buck)definitions.buck=['L1','U1',...(o.buck===2?['C8','C9']:o.buck===3?['C9','C8']:[])]
 if(o.gnss)definitions.gnss=['U10','J10']
 for(const [name,ids] of Object.entries(definitions)){
  const g=groupComponents(name,ids,o,o.groupMethod??o.method)
  packs[name]=g
  todo=[...new Set(todo.map(r=>ids.includes(r)?name:r))]
 }
 const count=todo.length-2""")
s=s.replace("length:75","length:count").replace("[75,{gap", "[count,{gap")
s=s.replace("if(o.limit&&prefix.length>=o.limit)break","if(o.limit&&ungroup(prefix).length>=o.limit)break")
s=s.replace("  const refs=todo.splice(0,n)", """  const refs=todo.splice(0,n)
  if(o.alt?.[refs[0]])opts={...opts,...o.alt[refs[0]]}""")
s=s.replace("return {o,prefix,record","return {o,prefix:ungroup(prefix),record")
open(p,'w').write(s)
