import fs from 'node:fs';
const label=process.argv[2]||'rfpack31',name=process.argv[3]||'five-layer-input',ground=process.argv[4]==='ground';
const input=JSON.parse(fs.readFileSync(`attempts/${label}/route-input.json`,'utf8'));
input.minTraceWidth=.1;input.defaultObstacleMargin=.1;input.minTraceToPadEdgeClearance=.1;input.minViaEdgeToPadEdgeClearance=.1;
input.connections=input.connections.filter(c=>ground||c.name!=='GND');
// Five routing layers map onto F.Cu, In2.Cu, In3.Cu, In4.Cu, B.Cu.
// In1.Cu remains a continuous ground reference; through vias still span all six.
const inverse={top:'top',inner2:'inner1',inner3:'inner2',inner4:'inner3',bottom:'bottom'};
input.layerCount=5;input.physicalLayerMap={top:'top',inner1:'inner2',inner2:'inner3',inner3:'inner4',bottom:'bottom'};
for(const o of input.obstacles)o.layers=o.layers.filter(l=>inverse[l]).map(l=>inverse[l]);
for(const c of input.connections)for(const p of c.pointsToConnect){if(p.layers)p.layers=p.layers.filter(l=>inverse[l]).map(l=>inverse[l]);else p.layer=inverse[p.layer]}
const raw=JSON.parse(fs.readFileSync('input-geometry.json','utf8'));
const rfNets=new Set(raw.netclasses.netclass_patterns.filter(n=>n.netclass==='RF50').map(n=>n.pattern));
for(const o of [...input.obstacles])if(o.connectedTo.some(n=>rfNets.has(n)))input.obstacles.push({...o,obstacleId:`RF50-pad-clearance-${o.obstacleId}`,width:o.width+.12,height:o.height+.12});
let id=0;
// Class clearance envelopes around the unmodified top-layer RF routing output.
for(const t of input.traces||[]){let prev;for(const q of t.route){if(q.route_type==='wire'&&prev?.route_type==='wire'&&q.layer===prev.layer){const dx=q.x-prev.x,dy=q.y-prev.y,w=Math.max(prev.width,q.width);input.obstacles.push({type:'rect',obstacleId:`RF50-clearance-${id++}`,center:{x:(q.x+prev.x)/2,y:(q.y+prev.y)/2},width:Math.hypot(dx,dy)+w+.12,height:w+.12,ccwRotationDegrees:Math.atan2(dy,dx)*180/Math.PI,layers:['top'],connectedTo:[t.connection_name]})}prev=q}}
fs.writeFileSync(`attempts/${label}/${name}.json`,JSON.stringify(input,null,2));
