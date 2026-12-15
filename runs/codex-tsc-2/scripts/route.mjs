import fs from 'node:fs';
import * as routers from '@tscircuit/capacity-autorouter';
const label=process.argv[2]??'pack3';const mode=process.argv[3]??'rf';const version=process.argv[4]??'9';
const parts=JSON.parse(fs.readFileSync('input-geometry.json'));
const placements=JSON.parse(fs.readFileSync(`attempts/${label}/placement.json`));
placements.push({componentId:'J20',center:{x:0,y:0},ccwRotationOffset:0});
const layers=process.env.RESERVE_GND?['top','inner1','inner2','inner3','bottom']:['top','inner1','inner2','inner3','inner4','bottom'];
const rfNets=JSON.parse(fs.readFileSync('hardware/c1/c1.kicad_pro')).net_settings.netclass_patterns.filter(n=>n.netclass==='RF50').map(n=>n.pattern);
const netPoints=new Map(), obstacles=[];
for(const f of parts){const place=placements.find(p=>p.componentId===f.ref);if(!place)throw Error('Missing '+f.ref);const rot=place.ccwRotationDegrees??place.ccwRotationOffset??0;const a=rot*Math.PI/180;
 for(const p of f.pads){if(!p.layers.some(l=>l.endsWith('.Cu')))continue;const center={x:place.center.x+p.offset.x*Math.cos(a)-p.offset.y*Math.sin(a),y:place.center.y+p.offset.x*Math.sin(a)+p.offset.y*Math.cos(a)};
 const ls=p.drill>0?layers:p.layers.includes('F.Cu')?['top']:['bottom'];
 const rotation=(p.rotation+rot)%360;
 const swap=Math.abs(rotation%180)===90; const width=swap?p.size.y:p.size.x;const height=swap?p.size.x:p.size.y;
 const net=p.net; const connected=net&&!net.startsWith('unconnected-');
 const cb=p.shape===6?p.copper_bbox:null;const obstacleCenter=cb?{x:place.center.x+cb.offsetFromCenter.x*Math.cos(a)-cb.offsetFromCenter.y*Math.sin(a),y:place.center.y+cb.offsetFromCenter.x*Math.sin(a)+cb.offsetFromCenter.y*Math.cos(a)}:center;const bodySwap=Math.abs(rot%180)===90;const ow=cb?(bodySwap?cb.height:cb.width):width,oh=cb?(bodySwap?cb.width:cb.height):height;
 obstacles.push({type:'rect',obstacleId:p.id,componentId:f.ref,layers:ls,center:obstacleCenter,width:ow,height:oh,connectedTo:connected?[net,p.id]:[],circuitJsonMetadata:{pcb_port_id:p.id,source_component_name:f.ref,source_port_name:p.number}});
 if(connected){if(!netPoints.has(net))netPoints.set(net,[]);const terminal={...center};if(process.env.INSET_PORTS&&f.ref==='J20'&&p.drill>0){const bx=16.5-.26,by=15.5-.26;terminal.x=(Math.max(center.x-width/2,-bx)+Math.min(center.x+width/2,bx))/2;terminal.y=(Math.max(center.y-height/2,-by)+Math.min(center.y+height/2,by))/2;}if(process.env.POUR_GND&&net==='GND'&&['J1','J2','J10'].includes(f.ref))continue;netPoints.get(net).push({...terminal,...(ls.length===1?{layer:ls[0]}:{layers:ls}),pcb_port_id:p.id,pointId:p.id,port_selector:`${f.ref}.${p.number}`});}
 }
 if(process.env.KEEPOUTS)for(const z of f.zones??[]){if(!z.tracks)continue;for(const poly of z.polygons){
  const xs=[...new Set(poly.map(p=>p.x))].sort((a,b)=>a-b),ys=[...new Set(poly.map(p=>p.y))].sort((a,b)=>a-b);
  function inside(p){let c=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const a=poly[i],b=poly[j];if((a.y>p.y)!=(b.y>p.y)&&p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x)c=!c}return c;}
  for(let ix=1;ix<xs.length;ix++)for(let iy=1;iy<ys.length;iy++){const x=(xs[ix]+xs[ix-1])/2,y=(ys[iy]+ys[iy-1])/2;if(!inside({x,y}))continue;
   const center={x:place.center.x+x*Math.cos(a)-y*Math.sin(a),y:place.center.y+x*Math.sin(a)+y*Math.cos(a)};const w=xs[ix]-xs[ix-1],h=ys[iy]-ys[iy-1];const swap=Math.abs(rot%180)===90;
   obstacles.push({type:'rect',obstacleId:`${f.ref}_keepout_${ix}_${iy}`,componentId:f.ref,layers:['top'],center,width:swap?h:w,height:swap?w:h,connectedTo:process.env.GROUND_KEEPOUT?['GND']:[]});
  }
 }}
}
const connections=[...netPoints].filter(([n,p])=>p.length>1).map(([name,pointsToConnect])=>({name,pointsToConnect,nominalTraceWidth:rfNets.includes(name)?.199:['VIN','VDD_HOST_1V8'].includes(name)?.5:undefined}));
const rf=mode==='rf';const vd=Number(process.env.VIA_DIA??.3);const clearance=Number(process.env.CLEARANCE??(process.env.CONSERVATIVE?.135:.1));
const srj={physicalLayerMap:process.env.RESERVE_GND?{top:'top',inner1:'inner2',inner2:'inner3',inner3:'inner4',bottom:'bottom'}:undefined,layerCount:rf?1:layers.length,allowBlindAndBuriedVias:false,allowViaInPad:!!process.env.VIA_IN_PAD&&!rf,minTraceWidth:rf?.199:.1,nominalTraceWidth:rf?.199:(process.env.CONSERVATIVE?.1:.127),minViaHoleDiameter:.15,minViaPadDiameter:vd,minViaDiameter:vd,min_via_hole_diameter:.15,min_via_pad_diameter:vd,defaultObstacleMargin:rf?.15:clearance,minTraceToPadEdgeClearance:rf?.15:clearance,minTraceToHoleEdgeClearance:.21,minViaEdgeToPadEdgeClearance:process.env.CONSERVATIVE?.15:.1,minViaHoleEdgeToViaHoleEdgeClearance:.25,minBoardEdgeClearance:process.env.INSET_PORTS?.35:.1,minPadEdgeToPadEdgeClearance:.1,bounds:{minX:-16.5,maxX:16.5,minY:-15.5,maxY:15.5},obstacles:rf?obstacles.filter(o=>o.layers.includes('top')).map(o=>({...o,layers:['top']})):obstacles,connections:connections.filter(c=>rf?rfNets.includes(c.name):mode==='all'||!rfNets.includes(c.name))};
if(rf)srj.connections=srj.connections.map(c=>({...c,pointsToConnect:c.pointsToConnect.map(p=>{const{layers,...q}=p;return {...q,layer:'top'}})}));
if(mode==='rest'){const rfout=JSON.parse(fs.readFileSync(`attempts/${label}/rf-output.json`));srj.traces=rfout.traces.map(t=>({...t,isFixed:true}));if(process.env.RF_REFERENCE){for(const t of srj.traces){let prev;for(const p of t.route){if(p.route_type==='wire'&&prev&&prev.layer===p.layer){srj.obstacles.push({type:'rect',obstacleId:`RF_REFERENCE_${srj.obstacles.length}`,layers:['inner1'],center:{x:(prev.x+p.x)/2,y:(prev.y+p.y)/2},width:Math.abs(prev.x-p.x)+.8,height:Math.abs(prev.y-p.y)+.8,connectedTo:['GND']});}prev=p.route_type==='wire'?p:undefined;}}}}
if(process.env.PAD_IDS)srj.obstacles=srj.obstacles.map(o=>({...o,ccwRotationDegrees:o.ccwRotationDegrees??0,connectedTo:[...o.connectedTo,`${o.layers.length>1?'pcb_plated_hole':'pcb_smtpad'}_${o.obstacleId}`]}));
fs.writeFileSync(`attempts/${label}/${mode}-input.json`,JSON.stringify(srj));
if(process.env.BUILD_ONLY)process.exit(0);
const Klass=version==='7'?routers.AutoroutingPipelineSolver7_MultiGraph:version==='4'?routers.AutoroutingPipelineSolver4:routers.AutoroutingPipelineSolver;
const s=new Klass(srj,{effort:Number(process.env.EFFORT??1)});let phase='',start=Date.now(),last=0,steps=0;
try{while(!s.solved&&!s.failed){s.step();steps++;const p=s.getCurrentPhase();if(p!==phase||Date.now()-last>15000){console.log(mode,'phase',p,'steps',steps,'seconds',((Date.now()-start)/1000).toFixed(1),s.activeSubSolver?.progress);phase=p;last=Date.now();try{let partial;try{partial=s.getOutputSimpleRouteJson()}catch{partial={...srj,traces:[...(srj.traces??[]),...s.getNewTracesBeforePowerExpansion()]}};if(partial.traces?.length){fs.writeFileSync(`attempts/${label}/${mode}-partial.json`,JSON.stringify(partial));fs.mkdirSync(`attempts/${label}/checkpoints`,{recursive:true});fs.writeFileSync(`attempts/${label}/checkpoints/${mode}-${steps}-${p}.json`,JSON.stringify(partial));}}catch{}}
 if(Date.now()-start>Number(process.env.LIMIT_MS??1200000)){console.log('TIME_LIMIT');break;}}
 fs.writeFileSync(`attempts/${label}/${mode}-preoutput-status.json`,JSON.stringify({solved:s.solved,failed:s.failed,error:s.error,subError:s.activeSubSolver?.error,phase:s.getCurrentPhase(),steps,seconds:(Date.now()-start)/1000},null,2));
 let out;try{out=s.getOutputSimpleRouteJson()}catch{out={...srj,traces:[...(srj.traces??[]),...s.getNewTracesBeforePowerExpansion()]}};out.connectionNetMap={};for(const t of out.traces??[]){let name=t.connection_name;const exact=connections.find(c=>c.name===name);if(exact)out.connectionNetMap[name]=name;else{const found=connections.filter(c=>name.startsWith(c.name)).sort((a,b)=>b.name.length-a.name.length)[0];if(found)out.connectionNetMap[name]=found.name;}}
 fs.writeFileSync(`attempts/${label}/${mode}-output.json`,JSON.stringify(out));
 const status={solved:s.solved,failed:s.failed,error:s.error,subError:s.activeSubSolver?.error,phase:s.getCurrentPhase(),steps,seconds:(Date.now()-start)/1000,traces:out.traces?.length};fs.writeFileSync(`attempts/${label}/${mode}-status.json`,JSON.stringify(status,null,2));console.log('END',JSON.stringify(status));
}catch(e){console.error(e);fs.writeFileSync(`attempts/${label}/${mode}-error.txt`,e.stack);process.exitCode=1;}
