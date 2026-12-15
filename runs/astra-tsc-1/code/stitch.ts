// Use the same ViaStitchSolver that @tscircuit/core runs for <board>.
// Pours are solver shapes. The through-hole exclusion mask projects copper
// obstacles from every layer onto the stitching layers.
import {SOLVERS} from '@tscircuit/core'
import {read,write,layers,isRF,dist} from './board'
import {solvePour,regionsForPour} from './pour'
import {traceObs,padObs,stats,rect} from './geometry'
import {resume} from './recover'
import {verify} from './clearance'
export function stitch(r,shapes,c={}){
 const ground='GND'
 const circuitJson=[{type:'source_net',name:ground,source_net_id:ground,subcircuit_connectivity_map_key:ground}]
 const addObs=(o)=>{
   let net=o.connectedTo[0]
   if(c.thermal&&net==='GND'&&['U5.49','U8.9'].includes(o.obstacleId?.split('#')[0]))return
   const m=net===ground?-.065:isRF(net)?.026:0
   if(o.via)circuitJson.push({type:'pcb_via',pcb_via_id:'via'+circuitJson.length,...o.center,outer_diameter:o.width,hole_diameter:o.drill})
   else if(o.componentId||o.keepout||net!=='GND'){
      circuitJson.push({type:'pcb_smtpad',pcb_smtpad_id:'mask'+circuitJson.length,layer:'top',shape:'rect',...o.center,width:o.width+2*m,height:o.height+2*m})
   }
 }
 for(const o of r.ob)addObs(o)
 for(const i of [0,1])for(const shape of shapes[i]){
   circuitJson.push({type:'pcb_copper_pour',shape:'brep',pcb_copper_pour_id:'pour'+circuitJson.length,layer:layers[i],source_net_id:ground,brep_shape:shape})
 }
 const options={sourceNetIds:[ground],layers:['top','inner1'],viaStitchPitch:c.pitch??3.1,viaHoleDiameter:.15,viaOuterDiameter:.3,pourEdgeClearance:c.edge??.025,
   obstacleClearance:.132,minimumViaSeparation:c.sep??.65,isTented:true}
 const solver=new SOLVERS.ViaStitchSolver({circuitJson,options})
 solver.solve()
 if(solver.failed)throw Error(solver.error)
 const vias=solver.getOutput().pcbVias
 const jobs=vias.map(v=>({
    t:{type:'pcb_trace',connection_name:ground,route:[{route_type:'via',x:v.x,y:v.y,from_layer:v.from_layer,to_layer:v.to_layer}]},
    j:{name:ground,ids:[],type:'stitch',span:0},info:{solver:'@tscircuit/core ViaStitchSolver',viaDiameter:v.outer_diameter,viaHoleDiameter:v.hole_diameter,parameters:options},via:v
 }))
 for(const {t} of jobs){const error=verify(t,r.features,!!c.thermal);if(error)throw Error('rejected stitch batch '+error)}
 return jobs
}
if(import.meta.main){
 const [src,dest,opt='{}']=process.argv.slice(2)
 const config=JSON.parse(opt)
 const b=read(src)
 const r=resume(b)
 const shapes=config.shapes?read(config.shapes):(await solvePour(b)).brep_shapes_by_region
 const jobs=stitch(r,shapes,config)
 console.log('stitch count',jobs.length)
 for(const {t,j,info} of jobs)r.retain(t,j,info)
 write(dest+'.json',{...r.out(),regions:b.regions,stitches:jobs.map(x=>x.via)})
}
