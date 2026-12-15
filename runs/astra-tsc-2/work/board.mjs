import fs from 'node:fs'
export const raw=JSON.parse(fs.readFileSync("pins.json"))
export const parts=Object.fromEntries(Object.values(raw).map(f=>[f.ref,{...f,pads:f.pads.filter(p=>p.layers.length)}]))
export const board={type:"pcb_board",pcb_board_id:"c1",center:{x:0,y:0},width:33,height:31,num_layers:6,thickness:1.6,outline:[{x:-16.5,y:-15.5},{x:16.5,y:-15.5},{x:16.5,y:15.5},{x:-16.5,y:15.5}]}
export const layers=['top','inner1','inner2','inner3','inner4','bottom']
export const rf=new Set(JSON.parse(fs.readFileSync("input/hardware/c1/c1.kicad_pro")).net_settings.netclass_patterns.filter(x=>x.netclass==='RF50').map(x=>x.pattern))
export const power=['VIN','VDD_HOST_1V8']
export const round=x=>Math.round(x*1e6)/1e6
export const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
export function rotate({x,y},rot) {
 const c=Math.round(Math.cos(rot*Math.PI/180)),s=Math.round(Math.sin(rot*Math.PI/180))
 return {x:x*c-y*s,y:x*s+y*c}
}
export function localToWorld(x,y,{center,ccwRotationOffset}){
 const p=rotate({x,y},ccwRotationOffset)
 return {x:round(center.x+p.x),y:round(center.y+p.y)}
}
export function rectOf(box,place){
 const a=localToWorld(box[0],box[1],place),b=localToWorld(box[2],box[3],place)
 return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,w:Math.abs(a.x-b.x),h:Math.abs(a.y-b.y)}
}
export function getPads(placements){
 return placements.flatMap(c=>parts[c.componentId].pads.map(p=>{
  const xy=localToWorld(p.x,p.y,c), rotation=(p.rotation+c.ccwRotationOffset)%360
  const [w,h]=rotation%180?[p.sy,p.sx]:[p.sx,p.sy]
  return {...p,...xy,rotation,w,h,...(p.bbox?{envelope:rectOf(p.bbox,c)}:{})}
 }))
}
export function mst(pads,cost=dist){
 if(pads.length<2)return []
 let joined=[pads[0]],rest=pads.slice(1),tree=[]
 while(rest.length){
  let best=Infinity,edge
  for(const a of joined)for(const b of rest){let d=cost(a,b);if(d<best){best=d;edge={a,b,d}}}
  if(!edge)break
  tree.push(edge);joined.push(edge.b);rest.splice(rest.indexOf(edge.b),1)
 }
 return tree
}
export const nets=pads=>Object.groupBy(pads,p=>p.net)
export const carrier={componentId:'J20',center:{x:0,y:0},ccwRotationOffset:0}
