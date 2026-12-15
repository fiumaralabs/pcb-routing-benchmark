import {CopperPourPipelineSolver,initializeManifoldGeometry} from '@tscircuit/copper-pour-solver'
import {layers,getPads,rf,round,localToWorld,board} from './board.mjs'
import {load,save,elements,padObs} from './rlib.mjs'
import fs from 'node:fs'

export function regions(opts={}){
 const bounds={minX:-board.width/2,minY:-board.height/2,maxX:board.width/2,maxY:board.height/2}
 return ['inner1','inner4','inner3','inner2','bottom','top'].map(layer=>{
  const margin=layer==='top'?(opts.top??.150):(opts.plane??.13)
  return {shape:'rect',layer,bounds,boardOutline:board.outline,outline:board.outline,
   connectivityKey:layer==='inner3'?'VDD_HOST_1V8':layer==='inner2'?(opts.layer2??'VIN'):'GND',
   padMargin:margin,traceMargin:margin,board_edge_margin:.25,use_thermal_reliefs:false,
   minThickness:layer==='top'?(opts.min??.11):(opts.minPlane??.13)}
 })
}
function bbox({x,y,w,h}){
 return {minX:x-w/2,minY:y-h/2,maxX:x+w/2,maxY:y+h/2}
}
export function geometry(data){
 const output=[]
 for(const p of getPads(data.prefix)){
  let shape={shape:'rect',bounds:bbox(p)}
  if(p.shape==='oval')shape={shape:'oval',x:p.x,y:p.y,width:p.w,height:p.h,ccwRotation:0}
  if(p.shape==='roundrect')shape={shape:'pill',x:p.x,y:p.y,width:p.w,height:p.h,radius:p.radius,ccwRotation:0}
  if(p.shape==='custom')shape={shape:'polygon',points:p.polygon.map(([x,y])=>localToWorld(x,y,{center:p,ccwRotationOffset:p.rotation}))}
  for(const layer of p.layers)output.push({padId:p.id,pcbComponentId:p.ref,connectivityKey:p.net,layer,isPlatedHole:!!p.drill,isSmtPad:!p.drill,...shape})
 }
 for(const o of padObs(data.prefix).filter(o=>o.kind==='rule')){
  output.push({padId:'keepout'+output.length,connectivityKey:'keepout',layer:'top',shape:'rect',bounds:bbox(o)})
 }
 for(const t of data.traces??[])for(const s of elements(t)){
  for(const layer of s.layers){
   const shape=s.kind==='wire'?{shape:'trace',width:s.width,segments:[s.a,s.b].map(({x,y})=>({x,y}))}:{shape:'circle',x:s.x,y:s.y,radius:s.d/2}
   output.push({padId:'trace'+output.length,connectivityKey:s.net,layer,...shape})
  }
 }
 return output
}
export async function pour(data,path,opts={}){
 const regionsForPour=regions(opts)
 await initializeManifoldGeometry()
 const input={regionsForPour,pads:geometry(data)}
 const solution=new CopperPourPipelineSolver(input).getOutput()
 const result=solution.brep_shapes_by_region.map((brep_shapes,i)=>{
  const region=regionsForPour[i]
  return {type:'pcb_copper_pour',pcb_copper_pour_id:'c1_pour_'+i,layer:region.layer,source_net_name:region.connectivityKey,shape:'brep',brep_shapes}
 })
 console.log('tscircuit pours',result.map(p=>[p.layer,p.source_net_name,p.brep_shapes.length].join('/')))
 if(result.some(p=>!p.brep_shapes.length))throw Error('Missing planar copper')
 // Export the refillable regions instead of a fixed polygon tessellation.
 fs.writeFileSync(path+'.pours.json',JSON.stringify(result))
 save(path+'.json',{...data,regions:regionsForPour})
}
if(process.argv[1]?.endsWith('/pour.mjs'))await pour(load(process.argv[2]),process.argv[3]||'trials/fill',JSON.parse(process.argv[4]||'{}'))
