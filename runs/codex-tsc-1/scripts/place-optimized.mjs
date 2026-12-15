import fs from 'node:fs';
import { SOLVERS } from '@tscircuit/core';
const data=JSON.parse(fs.readFileSync('input-geometry.json','utf8'));
const label=process.argv[2]||'pack1';
const strategy=process.argv[3]||'minimum_sum_squared_distance_to_network';
const gap=Number(process.argv[4]||0.15);
const dir=`attempts/${label}`;fs.mkdirSync(`${dir}/placement`,{recursive:true});
const components=data.parts.map(f=>({componentId:f.ref,...(f.ref==='J20'?{isStatic:true,center:{x:0,y:0},ccwRotationOffset:0}:{courtyard:f.courtyard}),pads:f.pads.filter(d=>d.layers.includes('F.Cu')).map(d=>({padId:d.id,networkId:d.net||d.id,type:'rect',offset:d.offset,size:{x:Math.abs(d.rotation%180)===90?d.height:d.width,y:Math.abs(d.rotation%180)===90?d.width:d.height}}))}));
const edgePads=components.find(c=>c.componentId==='J20').pads;
const obstacles=edgePads.map(p=>({obstacleId:`keepin-${p.padId}`,absoluteCenter:p.offset,width:p.size.x+2*Math.max(0,0.5-gap),height:p.size.y+2*Math.max(0,0.5-gap)}));
const weightedConnections=components.flatMap(c=>c.pads.filter(p=>p.networkId==='GND').map(p=>({padIds:[p.padId],weight:0,ignoreWeakConnections:true})));
const packFirst=[...data.parts].filter(f=>f.ref!=='J20').sort((a,b)=>b.courtyard.width*b.courtyard.height-a.courtyard.width*a.courtyard.height).map(f=>f.ref);
const input={components,obstacles,weightedConnections,packFirst,minGap:gap,bounds:{minX:-15,maxX:15,minY:-14,maxY:14},packOrderStrategy:'largest_to_smallest',packPlacementStrategy:strategy};
fs.writeFileSync(`${dir}/pack-input.json`,JSON.stringify(input,null,2));
const solver=new SOLVERS.PackSolver2(input);let count=-1,updates=0;const start=Date.now();
while(!solver.solved&&!solver.failed){solver.step();if(solver.packedComponents.length!==count){count=solver.packedComponents.length;fs.writeFileSync(`${dir}/placement/${String(updates++).padStart(3,'0')}.json`,JSON.stringify(solver.packedComponents));console.log('packed',count,'time',(Date.now()-start)/1000)}if(Date.now()-start>240000){console.log('Timeout');break}}
const output={...solver.getOutput(),solved:solver.solved,failed:solver.failed,error:solver.error||solver.activeSubSolver?.error,seconds:(Date.now()-start)/1000};
fs.writeFileSync(`${dir}/pack-output.json`,JSON.stringify(output,null,2));console.log(JSON.stringify({solved:output.solved,failed:output.failed,error:output.error,packed:output.packedComponents.length,seconds:output.seconds}));
