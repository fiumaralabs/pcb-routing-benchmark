import fs from 'node:fs';
import { SOLVERS } from '@tscircuit/core';
const data=JSON.parse(fs.readFileSync('input-geometry.json','utf8'));
const parts=data.parts.filter(f=>f.ref!=='J20');
const components=parts.map(f=>({componentId:f.ref,courtyard:f.courtyard,pads:f.pads.filter(d=>d.layers.includes('F.Cu')).map(d=>({padId:d.id,networkId:d.net||d.id,type:'rect',offset:d.offset,size:{x:Math.abs(d.rotation%180)===90?d.height:d.width,y:Math.abs(d.rotation%180)===90?d.width:d.height}}))}));
function bbox(cs){const b={minX:Infinity,minY:Infinity,maxX:-Infinity,maxY:-Infinity};for(const c of cs){const a=c.ccwRotationOffset*Math.PI/180,q=c.courtyard;const x=c.center.x+q.offsetFromCenter.x*Math.cos(a)-q.offsetFromCenter.y*Math.sin(a),y=c.center.y+q.offsetFromCenter.x*Math.sin(a)+q.offsetFromCenter.y*Math.cos(a);const w=c.ccwRotationOffset%180?q.height:q.width,h=c.ccwRotationOffset%180?q.width:q.height;b.minX=Math.min(b.minX,x-w/2);b.maxX=Math.max(b.maxX,x+w/2);b.minY=Math.min(b.minY,y-h/2);b.maxY=Math.max(b.maxY,y+h/2)}return {...b,width:b.maxX-b.minX,height:b.maxY-b.minY}}
const strategies=['minimum_sum_squared_distance_to_network','minimum_sum_distance_to_network','minimum_closest_sum_squared_distance','shortest_connection_along_outline'];
const orders=[[],[...parts].sort((a,b)=>b.courtyard.width*b.courtyard.height-a.courtyard.width*a.courtyard.height).map(c=>c.ref)];
let index=0;
for(const strategy of strategies)for(const order of orders)for(const gap of [0.05,0.15,0.3]){
 const label=`search${index++}`,dir=`attempts/${label}`;fs.mkdirSync(`${dir}/placement`,{recursive:true});
 const input={components,minGap:gap,packOrderStrategy:'largest_to_smallest',packPlacementStrategy:strategy,packFirst:order};
 const solver=new SOLVERS.PackSolver2(input);let count=-1,updates=0;const start=Date.now();
 while(!solver.solved&&!solver.failed){solver.step();if(solver.packedComponents.length!==count){count=solver.packedComponents.length;fs.writeFileSync(`${dir}/placement/${String(updates++).padStart(3,'0')}.json`,JSON.stringify(solver.packedComponents))}if(Date.now()-start>60000)break;}
 const output={...solver.getOutput(),solved:solver.solved,failed:solver.failed,error:solver.error||solver.activeSubSolver?.error,seconds:(Date.now()-start)/1000,bbox:bbox(solver.packedComponents)};
 fs.writeFileSync(`${dir}/pack-input.json`,JSON.stringify(input,null,2));fs.writeFileSync(`${dir}/pack-output.json`,JSON.stringify(output,null,2));console.log(JSON.stringify({label,strategy,areaOrder:!!order.length,gap,solved:output.solved,...output.bbox}));
}
