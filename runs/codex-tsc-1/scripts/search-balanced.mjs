import fs from 'node:fs';
import { SOLVERS } from '@tscircuit/core';
const data=JSON.parse(fs.readFileSync('input-geometry.json','utf8')),parts=data.parts;
const components=parts.map(f=>({componentId:f.ref,...(f.ref==='J20'?{isStatic:true,center:{x:0,y:0},ccwRotationOffset:0}:{courtyard:f.courtyard}),pads:f.pads.filter(d=>d.layers.includes('F.Cu')).map(d=>({padId:d.id,networkId:d.net||d.id,type:'rect',offset:d.offset,size:{x:Math.abs(d.rotation%180)===90?d.height:d.width,y:Math.abs(d.rotation%180)===90?d.width:d.height}}))}));
const sorted=[...parts].filter(f=>f.ref!=='J20').sort((a,b)=>b.courtyard.width*b.courtyard.height-a.courtyard.width*a.courtyard.height).map(f=>f.ref);
const match=['L4','C40','L5','C41','L6','C42'];
const major=['J1','U3','U5',...match,'J2','U8','U10','J10'];
const power=['U1','L1','L3','FB2','C1','C2','C3','C4','C8','C9','C22','C30','C31','C32','C33','C34','C35','C36','C37','C39','C43'];
const orders=[major,[...major,...power],[...major,'FB2','C36','C37','C39','C22','C30','C31','C32','C33','C34','C35','C43',...power],['J1','U3','U5',...match,'J2','U8','U10','J10','Y1','Y2',...power]];
const rf=new Set(data.netclasses.netclass_patterns.filter(n=>n.netclass==='RF50').map(n=>n.pattern));
let index=0;
for(const orderRaw of orders)for(const strategy of ['minimum_sum_squared_distance_to_network','minimum_sum_distance_to_network'])for(const weighted of [false,true]){
 const order=[...new Set(orderRaw)],label=`balanced${index++}`,dir=`attempts/${label}`;fs.mkdirSync(`${dir}/placement`,{recursive:true});const gap=.15;
 const edgePads=components.find(c=>c.componentId==='J20').pads;
 const obstacles=edgePads.map(p=>({obstacleId:`keepin-${p.padId}`,absoluteCenter:p.offset,width:p.size.x+2*(.5-gap),height:p.size.y+2*(.5-gap)}));
 const initialWeights=components.flatMap(c=>c.pads.filter(p=>c.componentId==='U3'&&p.networkId!=='/Modem and SIM/LTE_ANT').map(p=>({padIds:[p.padId],weight:0,ignoreWeakConnections:true})));
 const laterWeights=weighted?components.flatMap(c=>c.pads.filter(p=>p.networkId==='GND').map(p=>({padIds:[p.padId],weight:0,ignoreWeakConnections:true}))):undefined;
 const input={components,obstacles,weightedConnections:initialWeights,packFirst:[...order,...sorted.filter(n=>!order.includes(n))],minGap:gap,bounds:{minX:-15,maxX:15,minY:-14,maxY:14},packOrderStrategy:'largest_to_smallest',packPlacementStrategy:strategy};
 fs.writeFileSync(`${dir}/pack-input.json`,JSON.stringify({...input,afterModemWeights:laterWeights||[]},null,2));
 const solver=new SOLVERS.PackSolver2(input);let count=-1,updates=0;const start=Date.now();
 while(!solver.solved&&!solver.failed){solver.step();if(solver.packedComponents.length!==count){count=solver.packedComponents.length;fs.writeFileSync(`${dir}/placement/${String(updates++).padStart(3,'0')}.json`,JSON.stringify(solver.packedComponents));if(solver.packedComponents.some(c=>c.componentId==='U3'))solver.packInput.weightedConnections=laterWeights;}if(Date.now()-start>60000)break;}
 const nets={};for(const c of solver.packedComponents)for(const p of c.pads){if(rf.has(p.networkId))(nets[p.networkId]??=[]).push(p.absoluteCenter)}
 let score=0;const lengths={};for(const [n,ps]of Object.entries(nets)){const done=[ps[0]],todo=ps.slice(1);let length=0;while(todo.length){let d=Infinity,idx=0;for(let i=0;i<todo.length;i++)for(const p of done){const dd=Math.hypot(todo[i].x-p.x,todo[i].y-p.y);if(dd<d){d=dd;idx=i}}length+=d;done.push(...todo.splice(idx,1))}lengths[n]=length;score+=length}
 const decaps=[];const icPads=solver.packedComponents.filter(c=>c.componentId.startsWith('U')).flatMap(c=>c.pads);
 for(const c of solver.packedComponents.filter(c=>c.componentId.startsWith('C')))for(const p of c.pads)if(/VIN|VDD|VCC|DEC|REG/i.test(p.networkId)&&p.networkId!=='GND'){const ips=icPads.filter(q=>q.networkId===p.networkId);if(ips.length)decaps.push({ref:c.componentId,distance:Math.min(...ips.map(q=>Math.hypot(q.absoluteCenter.x-p.absoluteCenter.x,q.absoluteCenter.y-p.absoluteCenter.y)))})}
 decaps.sort((a,b)=>a.distance-b.distance);const median=decaps.length?decaps[Math.floor(decaps.length/2)].distance:999;
 const output={...solver.getOutput(),solved:solver.solved,failed:solver.failed,error:solver.error||solver.activeSubSolver?.error,seconds:(Date.now()-start)/1000,rfLowerBound:score,rfLengths:lengths,decaps,decapMedian:median};
 fs.writeFileSync(`${dir}/pack-output.json`,JSON.stringify(output,null,2));console.log(JSON.stringify({label,strategy,weighted,solved:output.solved,count,score,decapMedian:median,seconds:output.seconds,lengths}));
}
