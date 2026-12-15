import fs from 'node:fs';
import {PackSolver2} from 'calculate-packing';
const parts=JSON.parse(fs.readFileSync('input-geometry.json'));
const label=process.argv[2]??'pack1';
const gap=Number(process.argv[3]??0.1);
const strategy=process.argv[4]??'minimum_sum_squared_distance_to_network';
const pad=(p)=>({padId:p.id,networkId:(process.env.SIGNAL_ONLY&&p.net==='GND')?p.id:(p.net||p.id),type:'rect',offset:p.offset,size:Math.abs(p.rotation%180)===90?{x:p.size.y,y:p.size.x}:p.size});
const ring=parts.find(p=>p.ref==='J20');
const fixed=ring.pads.filter(p=>p.drill>0).map(p=>({componentId:p.id,isStatic:true,center:p.offset,ccwRotationOffset:0,courtyard:{offsetFromCenter:{x:0,y:0},width:pad(p).size.x+1-2*gap,height:pad(p).size.y+1-2*gap},pads:[{...pad(p),networkId:process.env.IGNORE_RING?p.id:pad(p).networkId,offset:{x:0,y:0}}]}));
let components=parts.filter(p=>p.ref!=='J20').map(p=>{const c=process.env.NORMALIZE_ORIGINS?p.courtyard.offsetFromCenter:{x:0,y:0};return {componentId:p.ref,pads:p.pads.map(d=>({...pad(d),offset:{x:d.offset.x-c.x,y:d.offset.y-c.y}})),courtyard:{...p.courtyard,offsetFromCenter:process.env.NORMALIZE_ORIGINS?{x:0,y:0}:p.courtyard.offsetFromCenter}}});
let cluster=null;
if(process.env.CLUSTER){
 const groupRefs=process.env.CLUSTER.split(',');
 const cs=new PackSolver2({components:components.filter(c=>groupRefs.includes(c.componentId)),minGap:gap,packOrderStrategy:'largest_to_smallest',packPlacementStrategy:strategy});cs.solve();
 if(!cs.solved)throw Error('cluster packing failed');cluster=cs.packedComponents;
 const bounds=cluster.map(c=>{const a=c.ccwRotationOffset*Math.PI/180;const cx=c.center.x+c.courtyard.offsetFromCenter.x*Math.cos(a)-c.courtyard.offsetFromCenter.y*Math.sin(a),cy=c.center.y+c.courtyard.offsetFromCenter.x*Math.sin(a)+c.courtyard.offsetFromCenter.y*Math.cos(a);const swap=Math.abs(c.ccwRotationOffset%180)===90;const w=swap?c.courtyard.height:c.courtyard.width,h=swap?c.courtyard.width:c.courtyard.height;return {x0:cx-w/2,x1:cx+w/2,y0:cy-h/2,y1:cy+h/2}});
 const x0=Math.min(...bounds.map(b=>b.x0)),x1=Math.max(...bounds.map(b=>b.x1)),y0=Math.min(...bounds.map(b=>b.y0)),y1=Math.max(...bounds.map(b=>b.y1));
 const ox=(x0+x1)/2,oy=(y0+y1)/2;cluster=cluster.map(c=>({...c,center:{x:c.center.x-ox,y:c.center.y-oy},pads:c.pads.map(p=>({...p,absoluteCenter:{x:p.absoluteCenter.x-ox,y:p.absoluteCenter.y-oy}}))}));
 components=components.filter(c=>!groupRefs.includes(c.componentId));components.push({componentId:'MODEM',courtyard:{offsetFromCenter:{x:0,y:0},width:x1-x0,height:y1-y0},pads:cluster.flatMap(c=>c.pads.map(p=>({padId:p.padId,networkId:p.networkId,type:'rect',offset:p.absoluteCenter,size:p.size})))});
}
function flatten(packed){return packed.filter(p=>!p.isStatic).flatMap(p=>p.componentId==='MODEM'?cluster.map(c=>{const a=p.ccwRotationOffset*Math.PI/180;return {...c,center:{x:p.center.x+c.center.x*Math.cos(a)-c.center.y*Math.sin(a),y:p.center.y+c.center.x*Math.sin(a)+c.center.y*Math.cos(a)},ccwRotationOffset:(c.ccwRotationOffset+p.ccwRotationOffset)%360,pads:undefined}}):[p])}
function exportPlacement(ps){return flatten(ps).map(p=>{if(!process.env.NORMALIZE_ORIGINS)return p;const c=parts.find(f=>f.ref===p.componentId).courtyard.offsetFromCenter,a=p.ccwRotationOffset*Math.PI/180;return {...p,center:{x:p.center.x-c.x*Math.cos(a)+c.y*Math.sin(a),y:p.center.y-c.x*Math.sin(a)-c.y*Math.cos(a)}}})}
const weightedConnections=[];
const nets=new Map();for(const p of parts)for(const d of p.pads){if(!nets.has(d.net))nets.set(d.net,[]);nets.get(d.net).push(d.id)}
for(const [net,ids] of nets)if(ids.length>1)weightedConnections.push({padIds:ids,weight:/ANT|RF/.test(net)?30:/GND/.test(net)?0.01:/VDD|VCC|VBAT/.test(net)?0.4:2});
const input={components:[...fixed,...components],bounds:{minX:process.env.KEEPIN?-15.00001:-16.24,maxX:process.env.KEEPIN?15.00001:16.24,minY:process.env.KEEPIN?-14.00001:-15.24,maxY:process.env.KEEPIN?14.00001:15.24},minGap:gap,boundaryOutline:process.env.BOUNDARY?[{x:-15,y:-14},{x:15,y:-14},{x:15,y:14},{x:-15,y:14}]:undefined,packOrderStrategy:'largest_to_smallest',packPlacementStrategy:strategy,weightedConnections,packFirst:(process.argv[5]??'').split(',').filter(Boolean)};
fs.mkdirSync(`attempts/${label}`,{recursive:true});fs.writeFileSync(`attempts/${label}/pack-input.json`,JSON.stringify(input));
const s=new PackSolver2(input);let count=0;let start=Date.now();
while(!s.solved&&!s.failed){s.step();if(s.packedComponents.length!==count){count=s.packedComponents.length;let out=exportPlacement(s.packedComponents);fs.writeFileSync(`attempts/${label}/placement-${out.length}.json`,JSON.stringify(out));console.log(label,out.length,s.componentToPack?.componentId,((Date.now()-start)/1000).toFixed(1));}if(Date.now()-start>180000){console.log('TIME LIMIT');break;}}
const out=exportPlacement(s.packedComponents);fs.writeFileSync(`attempts/${label}/placement.json`,JSON.stringify(out,null,2));
fs.writeFileSync(`attempts/${label}/status.json`,JSON.stringify({solved:s.solved,failed:s.failed,error:s.error,subError:s.activeSubSolver?.error,placed:out.length,timeMs:Date.now()-start}));if(s.failed)fs.writeFileSync(`attempts/${label}/rejected.json`,JSON.stringify(s.activeSubSolver?.rejectedCandidates));console.log('END',s.solved,s.failed,s.error,s.activeSubSolver?.error,out.length);
