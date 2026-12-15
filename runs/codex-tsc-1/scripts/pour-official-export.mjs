import fs from 'node:fs';
import { SOLVERS } from '@tscircuit/core';
import { CopperPourPipelineSolver, initializeManifoldGeometry } from '@tscircuit/copper-pour-solver';
import { CircuitJsonToKicadPcbConverter } from 'circuit-json-to-kicad';
const label=process.argv[2]||'rfpack31',routeName=process.argv[3]||'signal1',dir=`attempts/${label}/${routeName}`;
const world=JSON.parse(fs.readFileSync(`attempts/${label}/world-geometry.json`,'utf8'));
const srj=JSON.parse(fs.readFileSync(`${dir}/route-output.json`,'utf8'));
const allLayers=['top','inner1','inner2','inner3','inner4','bottom'];
const pads=[],stitchObstacles=[],baseJson=[{type:'pcb_board',pcb_board_id:'pcb_board_1',center:{x:0,y:0},width:33,height:31,num_layers:6,thickness:1.6},{type:'source_net',source_net_id:'GND',name:'GND',member_source_group_ids:[],subcircuit_connectivity_map_key:'GND'}];
let id=0;
for(const p of world.padGeometry){for(const layer of p.worldLayers){const common={padId:p.id,connectivityKey:p.net||p.id,layer,isPlatedHole:!!p.drill,isSmtPad:!p.drill};let shape;
 if(p.shape===0)shape={...common,shape:'circle',x:p.world.x,y:p.world.y,radius:p.width/2};
 else if(p.shape===2)shape={...common,shape:'oval',x:p.world.x,y:p.world.y,width:p.width,height:p.height,ccwRotation:p.worldRotation};
 else if(p.shape===4)shape={...common,shape:'pill',x:p.world.x,y:p.world.y,width:p.width,height:p.height,radius:p.radius,ccwRotation:p.worldRotation,pcbComponentId:p.ref};
 else if(p.shape===6){const obs=srj.obstacles.find(o=>o.obstacleId===p.id);shape={...common,shape:'rotated_rect',x:obs.center.x,y:obs.center.y,width:obs.width,height:obs.height,ccwRotation:obs.ccwRotationDegrees}}
 else shape={...common,shape:'rotated_rect',x:p.world.x,y:p.world.y,width:p.width,height:p.height,ccwRotation:p.worldRotation};pads.push(shape);
 }
 const obs=srj.obstacles.find(o=>o.obstacleId===p.id);if(obs)stitchObstacles.push({type:'pcb_smtpad',pcb_smtpad_id:`stitch-obstacle-${id++}`,pcb_component_id:p.ref,shape:'rotated_rect',x:obs.center.x,y:obs.center.y,width:obs.width,height:obs.height,ccw_rotation:obs.ccwRotationDegrees||0,layer:'top'});
}
for(const z of world.keepoutGeometry){for(const layer of z.worldLayers)if(z.pour)pads.push({padId:`keepout-${id++}`,connectivityKey:`keepout:${z.ref}`,layer,shape:'polygon',points:z.worldPoints});if(z.vias)stitchObstacles.push({type:'pcb_smtpad',pcb_smtpad_id:`stitch-keepout-${id++}`,pcb_component_id:z.ref,shape:'polygon',points:z.worldPoints,layer:'top'});}
const occupiedVias=[];
for(const t of srj.traces||[]){let prev;
 for(const q of t.route){if(q.route_type==='wire'){
  if(prev&&prev.layer===q.layer){const width=q.width||prev.width;const segments=[{x:prev.x,y:prev.y},{x:q.x,y:q.y}];pads.push({padId:`trace-${id++}`,connectivityKey:t.connection_name,layer:q.layer,shape:'trace',width,segments});const dx=q.x-prev.x,dy=q.y-prev.y;
   stitchObstacles.push({type:'pcb_smtpad',pcb_smtpad_id:`stitch-trace-${id++}`,pcb_component_id:'routing',shape:'rotated_rect',x:(q.x+prev.x)/2,y:(q.y+prev.y)/2,width:Math.hypot(dx,dy)+width,height:width,ccw_rotation:Math.atan2(dy,dx)*180/Math.PI,layer:'top'});
  }prev=q;
 }else if(q.route_type==='via'){
  for(const layer of allLayers)pads.push({padId:`via-${id++}`,connectivityKey:t.connection_name,layer,shape:'circle',x:q.x,y:q.y,radius:(q.via_diameter||.35)/2});
  occupiedVias.push({type:'pcb_via',pcb_via_id:`occupied-via-${id++}`,x:q.x,y:q.y,outer_diameter:q.via_diameter||.35,hole_diameter:q.via_hole_diameter||.15,layers:allLayers});prev={...q,layer:q.to_layer};
 }}
}
const outline=[{x:-16.5,y:-15.5},{x:16.5,y:-15.5},{x:16.5,y:15.5},{x:-16.5,y:15.5}];
const pourLayers=['top','inner1','bottom'];
const regions=pourLayers.map(layer=>({shape:'rect',layer,bounds:{minX:-16.5,maxX:16.5,minY:-15.5,maxY:15.5},outline,boardEdgeOutline:outline,boardOutline:outline,connectivityKey:'GND',padMargin:.155,traceMargin:.155,board_edge_margin:.255,use_thermal_reliefs:false}));
await initializeManifoldGeometry();
const solver=new CopperPourPipelineSolver({regionsForPour:regions,pads});solver.solve();const pours=solver.getOutput();
const pourJson=pours.brep_shapes_by_region.flatMap((shapes,i)=>shapes.map((brep_shape,j)=>({type:'pcb_copper_pour',pcb_copper_pour_id:`gnd-${pourLayers[i]}-${j}`,shape:'brep',layer:pourLayers[i],source_net_id:'GND',subcircuit_connectivity_map_key:'GND',covered_with_solder_mask:true,brep_shape})));
const stitchInput={circuitJson:[...baseJson,...pourJson,...stitchObstacles,...occupiedVias],options:{sourceNetIds:['GND'],layers:['top','bottom'],viaStitchPitch:Number(process.argv[4]||1.5),viaHoleDiameter:.15,viaOuterDiameter:.35,pourEdgeClearance:.05,obstacleClearance:.22,minimumViaSeparation:.5,isTented:true}};
const stitcher=new SOLVERS.ViaStitchSolver(stitchInput);stitcher.solve();const vias=stitcher.getOutput().pcbVias;
const output=[...baseJson,...pourJson,...vias];
fs.writeFileSync(`${dir}/pour-input.json`,JSON.stringify({regionsForPour:regions,pads},null,2));fs.writeFileSync(`${dir}/copper.circuit.json`,JSON.stringify(output,null,2));fs.writeFileSync(`${dir}/stitch-input.json`,JSON.stringify(stitchInput));
const converter=new CircuitJsonToKicadPcbConverter(output);converter.runUntilFinished();fs.writeFileSync(`${dir}/copper.kicad_pcb`,converter.getOutputString());
console.log(JSON.stringify({pours:pourJson.length,stitchVias:vias.length,solver:solver.solved,stitcher:stitcher.solved}));
