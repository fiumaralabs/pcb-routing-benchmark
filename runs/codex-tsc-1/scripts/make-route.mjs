import fs from 'node:fs';
const label=process.argv[2]||'ring7',dir=`attempts/${label}`;
const data=JSON.parse(fs.readFileSync('input-geometry.json','utf8')),packed=JSON.parse(fs.readFileSync(`${dir}/pack-output.json`,'utf8'));
if(!packed.solved||packed.packedComponents.length!==78)throw Error('Incomplete packing');
const layerMap={'F.Cu':'top','In1.Cu':'inner1','In2.Cu':'inner2','In3.Cu':'inner3','In4.Cu':'inner4','B.Cu':'bottom'},allLayers=Object.values(layerMap);
const placements=Object.fromEntries(packed.packedComponents.map(c=>[c.componentId,{x:c.center.x,y:c.center.y,rotation:c.ccwRotationOffset||0}]));
const netclasses=Object.fromEntries(data.netclasses.netclass_patterns.map(n=>[n.pattern,n.netclass]));
const byNet=new Map(),obstacles=[],padGeometry=[],keepoutGeometry=[];
for(const f of data.parts){const pos=placements[f.ref],r=pos.rotation*Math.PI/180;const world=p=>({x:pos.x+p.x*Math.cos(r)-p.y*Math.sin(r),y:pos.y+p.x*Math.sin(r)+p.y*Math.cos(r)});
 for(const p of f.pads){if(!p.layers.length)continue;const point=world(p.offset),rotation=(p.rotation+pos.rotation)%360,layers=allLayers.filter(l=>p.layers.some(k=>layerMap[k]===l));
 const obstacle={type:'rect',obstacleId:p.id,center:point,width:p.width,height:p.height,ccwRotationDegrees:rotation,layers,connectedTo:p.net?[p.net]:[],...(p.shape===0?{shape:'circle'}:{}),circuitJsonMetadata:{pcb_port_id:p.id,source_component_name:f.ref,source_port_name:p.number}};
 if(p.shape===6){obstacle.center=world(p.copper_bounds.offsetFromCenter);obstacle.width=p.copper_bounds.width;obstacle.height=p.copper_bounds.height;obstacle.ccwRotationDegrees=pos.rotation}
 obstacles.push(obstacle);padGeometry.push({...p,ref:f.ref,world:point,worldRotation:rotation,worldLayers:layers});
 if(p.net&&!p.net.startsWith('unconnected-')){
  // U.FL ground-pad copper is entirely inside a tracks-forbidden rule area.
  // These pads connect at their boundary to the automatically generated GND pour.
  if(f.keepouts?.length&&p.net==='GND')continue;
  const anchor=f.ref==='J20'&&p.drill?{x:Math.max(-16,Math.min(16,point.x)),y:Math.max(-15,Math.min(15,point.y))}:point;
  const pts=byNet.get(p.net)||[];pts.push({...anchor,...(layers.length===1?{layer:layers[0]}:{layers}),pointId:p.id,pcb_port_id:p.id,port_selector:`${f.ref}.${p.number}`});byNet.set(p.net,pts)
 }
 }
 for(const [zi,z]of (f.keepouts||[]).entries()){
  const layers=allLayers.filter(l=>z.layers.some(k=>layerMap[k]===l));
  keepoutGeometry.push({...z,ref:f.ref,worldPoints:z.points.map(world),worldLayers:layers});
  if(!z.tracks)continue;
  // Exact rectangular decomposition of the axis-aligned original rule-area polygon.
  const xs=[...new Set(z.points.map(p=>p.x))].sort((a,b)=>a-b);
  for(let i=1;i<xs.length;i++){const x=(xs[i-1]+xs[i])/2,ys=[];
   for(let j=0;j<z.points.length;j++){const a=z.points[j],b=z.points[(j+1)%z.points.length];if((a.x<=x&&x<b.x)||(b.x<=x&&x<a.x))ys.push(a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x))}
   ys.sort((a,b)=>a-b);for(let j=0;j+1<ys.length;j+=2)obstacles.push({type:'rect',obstacleId:`keepout-${f.ref}-${zi}-${i}-${j}`,center:world({x,y:(ys[j]+ys[j+1])/2}),width:xs[i]-xs[i-1],height:ys[j+1]-ys[j],ccwRotationDegrees:pos.rotation,layers,connectedTo:[]});
  }
 }
}
// Physical board-edge clearance is an obstacle, as well as a routing tolerance.
for(const [id,x,y,w,h]of [['left',-26.25,0,20,60],['right',26.25,0,20,60],['bottom',0,-25.25,60,20],['top',0,25.25,60,20]])obstacles.push({type:'rect',obstacleId:`board-edge-${id}`,center:{x,y},width:w,height:h,layers:allLayers,connectedTo:[]});
const connections=[...byNet].filter(([n,p])=>p.length>1).map(([name,pointsToConnect])=>({name,pointsToConnect,nominalTraceWidth:netclasses[name]==='RF50'?0.199:netclasses[name]==='Power'?0.5:0.127}));
const srj={layerCount:6,allowBlindAndBuriedVias:false,minTraceWidth:0.127,nominalTraceWidth:0.127,minViaPadDiameter:0.35,minViaHoleDiameter:0.15,min_via_pad_diameter:0.35,min_via_hole_diameter:0.15,defaultObstacleMargin:0.15,minTraceToPadEdgeClearance:0.15,minTraceToHoleEdgeClearance:0.2,minViaEdgeToPadEdgeClearance:0.15,minViaHoleEdgeToViaHoleEdgeClearance:0.2,minPlatedHoleDrillEdgeToDrillEdgeClearance:0.2,minPadEdgeToPadEdgeClearance:0.1,minBoardEdgeClearance:0.25,allowViaInPad:false,bounds:{minX:-16.5,maxX:16.5,minY:-15.5,maxY:15.5},obstacles,connections};
const rfSrj={...srj,layerCount:1,minTraceWidth:0.199,nominalTraceWidth:0.199,obstacles:obstacles.filter(o=>o.layers.includes('top')).map(o=>({...o,layers:['top']})),connections:connections.filter(c=>netclasses[c.name]==='RF50')};
if(process.argv[3]){
 const rf=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
 srj.traces=rf.traces.map(t=>({...t,isFixed:true}));srj.connections=connections.filter(c=>netclasses[c.name]!=='RF50');
}
fs.writeFileSync(`${dir}/placement.json`,JSON.stringify(placements,null,2));fs.writeFileSync(`${dir}/route-input.json`,JSON.stringify(srj,null,2));fs.writeFileSync(`${dir}/rf-input.json`,JSON.stringify(rfSrj,null,2));fs.writeFileSync(`${dir}/world-geometry.json`,JSON.stringify({padGeometry,keepoutGeometry},null,2));console.log('connections',connections.length,'points',connections.reduce((n,c)=>n+c.pointsToConnect.length,0),'obstacles',obstacles.length,'rf',rfSrj.connections.length);
