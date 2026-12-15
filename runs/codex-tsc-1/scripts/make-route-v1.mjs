import fs from 'node:fs';
const label=process.argv[2]||'ring7',dir=`attempts/${label}`;
const data=JSON.parse(fs.readFileSync('input-geometry.json','utf8')),packed=JSON.parse(fs.readFileSync(`${dir}/pack-output.json`,'utf8'));
if(!packed.solved||packed.packedComponents.length!==78)throw Error('Incomplete packing');
const layerMap={'F.Cu':'top','In1.Cu':'inner1','In2.Cu':'inner2','In3.Cu':'inner3','In4.Cu':'inner4','B.Cu':'bottom'};
const placements=Object.fromEntries(packed.packedComponents.map(c=>[c.componentId,{x:c.center.x,y:c.center.y,rotation:c.ccwRotationOffset||0}]));
const netclasses=Object.fromEntries(data.netclasses.netclass_patterns.map(n=>[n.pattern,n.netclass]));
const byNet=new Map(),obstacles=[];
for(const f of data.parts){const pos=placements[f.ref],r=pos.rotation*Math.PI/180;for(const p of f.pads){if(!p.layers.length)continue;const point={x:pos.x+p.offset.x*Math.cos(r)-p.offset.y*Math.sin(r),y:pos.y+p.offset.x*Math.sin(r)+p.offset.y*Math.cos(r)};const rotation=(p.rotation+pos.rotation)%360,layers=['top','inner1','inner2','inner3','inner4','bottom'].filter(l=>p.layers.some(k=>layerMap[k]===l));
 obstacles.push({type:'rect',obstacleId:p.id,center:point,width:p.width,height:p.height,ccwRotationDegrees:rotation,layers,connectedTo:p.net?[p.net]:[],...(p.shape===0?{shape:'circle'}:{}),circuitJsonMetadata:{pcb_port_id:p.id,source_component_name:f.ref,source_port_name:p.number}});
 if(p.net&&!p.net.startsWith('unconnected-')){const pts=byNet.get(p.net)||[];pts.push({...point,...(layers.length===1?{layer:layers[0]}:{layers}),pointId:p.id,pcb_port_id:p.id,port_selector:`${f.ref}.${p.number}`});byNet.set(p.net,pts)}
}}
const connections=[...byNet].filter(([n,p])=>p.length>1).map(([name,pointsToConnect])=>({name,pointsToConnect,nominalTraceWidth:netclasses[name]==='RF50'?0.199:netclasses[name]==='Power'?0.5:0.127}));
const buses=connections.filter(c=>netclasses[c.name]==='RF50').map((c,i)=>({busId:`RF50_${i}`,connectionNames:[c.name],allowedLayers:['top'],traceWidth:0.199}));
const srj={layerCount:6,allowBlindAndBuriedVias:false,minTraceWidth:0.1,nominalTraceWidth:0.127,minViaPadDiameter:0.3,minViaHoleDiameter:0.15,min_via_pad_diameter:0.3,min_via_hole_diameter:0.15,defaultObstacleMargin:0.15,minTraceToPadEdgeClearance:0.15,minViaEdgeToPadEdgeClearance:0.15,minViaHoleEdgeToViaHoleEdgeClearance:0.2,minPlatedHoleDrillEdgeToDrillEdgeClearance:0.2,minPadEdgeToPadEdgeClearance:0.1,minBoardEdgeClearance:0.25,allowViaInPad:false,bounds:{minX:-16.5,maxX:16.5,minY:-15.5,maxY:15.5},obstacles,connections,buses};
fs.writeFileSync(`${dir}/placement.json`,JSON.stringify(placements,null,2));fs.writeFileSync(`${dir}/route-input.json`,JSON.stringify(srj,null,2));console.log('connections',connections.length,'points',connections.reduce((n,c)=>n+c.pointsToConnect.length,0),'obstacles',obstacles.length);
