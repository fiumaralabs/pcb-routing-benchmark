import {SOLVERS} from '@tscircuit/core'
import {load,save,measures,elements,point,padObs,routeId,isEdge} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {verify,geometry} from './validate.mjs'
import {objects} from './close.mjs'
function stitchTrace(v){
 return {type:'pcb_trace',pcb_trace_id:v.pcb_via_id,connection_name:v.source_net_id,
  viaDiameter:v.outer_diameter,viaDrill:v.hole_diameter,link:v.pcb_via_id,
  route:[{route_type:'via',from_layer:v.from_layer,to_layer:v.to_layer,x:v.x,y:v.y}],stitch:v}
}
export function stitch(data,pours,opts={}){
 const o=objects(data),pads=padObs(data.prefix)
 const ref=p=>p.ref==='J1'||p.ref==='J2'||p.ref==='J10'
 const shields=pads.filter(p=>p.net==='GND'&&ref(p))
 const rfLines=o.filter(p=>p.kind==='wire'&&rf.has(p.net))
 const thermal=pads.filter(p=>p.net==='GND'&&(p.ref==='J20'&&p.layers.length===1||p.ref==='U3'&&+p.id.split('.')[1].split(':')[0]>=89&&+p.id.split('.')[1].split(':')[0]<=94))
 const circuitJson=[{type:'source_net',source_net_id:'GND',name:'GND'},...pours.filter(p=>p.source_net_name==='GND').flatMap(p=>p.brep_shapes.map((b,i)=>({type:'pcb_copper_pour',shape:'brep',source_net_id:'GND',layer:p.layer,pcb_copper_pour_id:p.pcb_copper_pour_id+'_'+i,brep_shape:b})))]
 for(const p of pads)circuitJson.push({type:'pcb_smtpad',shape:'rect',x:p.x,y:p.y,width:p.w,height:p.h,layer:p.layers[0]})
 for(const s of o.filter(o=>o.kind==='via'))circuitJson.push({type:'pcb_via',x:s.x,y:s.y,outer_diameter:s.d,hole_diameter:s.hole,pcb_via_id:'existing'+circuitJson.length})
 // Restrict stitching to the RF launches, return corridors and exposed thermal lands.
 // Exclude grid cells outside the domain or obstructed by any of the six layers.
 let added=[]
 for(let kind of opts.domains??['rf','thermal']){
  const pitch=kind==='rf'?opts.pitch??.8:opts.thermalPitch??1.25
  const gap=kind==='rf'?opts.gap??1.0:opts.thermalGap??2.3
  const options={sourceNetIds:['GND'],layers:['top','bottom'],viaHoleDiameter:.15,viaOuterDiameter:.3,isTented:true,
    viaStitchPitch:pitch,obstacleClearance:.115,pourEdgeClearance:.035,minimumViaSeparation:gap}
  const mask=[]
  const col=Math.ceil(board.width*.5/pitch),row=Math.ceil(board.height*.5/pitch)
  for(let i=-col;i<=col;i++)for(let j=-row;j<=row;j++){
    const q={x:i*pitch,y:j*pitch,kind:'via',outer_diameter:.3,hole_diameter:.15,source_net_id:'GND'}
    let domain=kind==='rf'?shields.some(p=>geometry(p,q)<(opts.shield??.84))||rfLines.some(s=>geometry(s,q)<(opts.rf??1.42)):
      thermal.some(p=>geometry(p,q)<(opts.thermal??.72))
    if(!domain||verify(stitchTrace(q),o,{viaEdge:.205}).length)mask.push({type:'pcb_hole',hole_shape:'circle',hole_diameter:.01,x:q.x,y:q.y})
  }
  const solver=new SOLVERS.ViaStitchSolver({circuitJson:circuitJson.concat(mask),options})
  solver.solve()
  const solution=solver.getOutput()
  for(let v of solution.pcbVias){
   let t=stitchTrace(v)
   if(verify(t,o,{viaEdge:.20}).length)throw Error('Stitch verification failure')
   o.push(...elements(t));added.push(t);circuitJson.push(v)
  }
  if(opts.verbose)console.log(kind,solution.pcbVias.length)
 }
 const nearest=shields.map(p=>Math.min(...o.filter(s=>s.net==='GND'&&s.kind==='via').map(q=>geometry(p,q))))
 const th=thermal.filter(p=>p.ref==='J20').map(p=>Math.min(...o.filter(s=>s.net==='GND'&&s.kind==='via').map(q=>geometry(p,q))))
 return {added,nearest,th}
}
if(process.argv[1]?.endsWith('/stitch.mjs')){
 const file=load(process.argv[2]||'trials/b6.json'),pours=load(process.argv[3]||'trials/b6-pour.pours.json')
 for(let opts of JSON.parse(process.argv[5]||'[{}]')){
  let {added,nearest,th}=stitch(file,pours,{...opts,verbose:true})
  const vec=vs=>vs.map(x=>+x.toFixed(2)).join(' ')
  console.log(opts,'added',added.length,'nearest shields',vec(nearest),'thermals',vec(th))
  if(process.argv[4])save(process.argv[4],{...file,stitchOptions:opts,traces:file.traces.concat(added)})
 }
}
