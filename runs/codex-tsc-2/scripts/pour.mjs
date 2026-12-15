import fs from 'node:fs';
import {CopperPourPipelineSolver,initializeManifoldGeometry} from '@tscircuit/copper-pour-solver';
const label=process.argv[2];const routeFile=process.argv[3]??`attempts/${label}/rest-output.json`;
const srj=JSON.parse(fs.readFileSync(routeFile));const original=JSON.parse(fs.readFileSync(`attempts/${label}/rest-input.json`));
const physicalLayer=l=>srj.physicalLayerMap?.[l]??l;
const layers=['top','inner1','inner2','inner3','inner4','bottom'];
const netNames=[...new Set(JSON.parse(fs.readFileSync('input-geometry.json')).flatMap(f=>f.pads.map(p=>p.net)).filter(Boolean))].sort((a,b)=>b.length-a.length);
const resolveNet=n=>srj.connectionNetMap?.[n]??netNames.find(k=>n===k||n.startsWith(k+'_'))??n;
const pads=[];
for(const o of original.obstacles){for(const layer of [...new Set([...(o.pourLayers??o.layers).map(physicalLayer),...(srj.physicalLayerMap&&(o.pourLayers??o.layers).length>1?['inner1']:[])])]){pads.push({padId:o.obstacleId,connectivityKey:o.obstacleId?.includes('keepout')?'KEEPOUT':resolveNet(o.connectedTo.find(k=>netNames.some(n=>k===n||k.startsWith(n+'_')))??o.connectedTo[0]??o.obstacleId),layer,shape:'rect',bounds:{minX:o.center.x-o.width/2-(o.obstacleId?.includes('keepout')?0:.16),maxX:o.center.x+o.width/2+(o.obstacleId?.includes('keepout')?0:.16),minY:o.center.y-o.height/2-(o.obstacleId?.includes('keepout')?0:.16),maxY:o.center.y+o.height/2+(o.obstacleId?.includes('keepout')?0:.16)}})}}
for(const t of srj.traces??[]){const net=resolveNet(t.connection_name);let last=null;for(let i=0;i<t.route.length;i++){const p=t.route[i];
 if(p.route_type==='via'){for(const layer of layers)pads.push({padId:`${t.pcb_trace_id}_${i}_${layer}`,connectivityKey:net,layer,shape:'circle',x:p.x,y:p.y,radius:(p.via_diameter??.3)/2+.16});last=null;}
 else if(p.route_type==='wire'){if(last&&last.layer===p.layer)pads.push({padId:`${t.pcb_trace_id}_${i}`,connectivityKey:net,layer:physicalLayer(p.layer),shape:'trace',width:last.width,segments:[{x:last.x,y:last.y},{x:p.x,y:p.y}]});last=p;}
 else last=null;
}}
const pourLayers=process.env.POUR_LAYERS?process.env.POUR_LAYERS.split(','):layers;
let regionsForPour=pourLayers.map(layer=>({shape:'rect',layer,bounds:original.bounds,connectivityKey:'GND',padMargin:0,traceMargin:.16,board_edge_margin:.26,use_thermal_reliefs:false}));
if(process.env.RF_TOP){const rfNames=new Set(JSON.parse(fs.readFileSync('hardware/c1/c1.kicad_pro')).net_settings.netclass_patterns.filter(n=>n.netclass==='RF50').map(n=>n.pattern));const rfTraces=srj.traces.filter(t=>rfNames.has(resolveNet(t.connection_name)));regionsForPour=regionsForPour.flatMap(region=>region.layer!=='top'?[region]:rfTraces.map(t=>{const points=t.route.filter(p=>p.route_type==='wire'),margin=Number(process.env.RF_POUR_MARGIN??2.5);return{...region,bounds:{minX:Math.max(original.bounds.minX,Math.min(...points.map(p=>p.x))-margin),maxX:Math.min(original.bounds.maxX,Math.max(...points.map(p=>p.x))+margin),minY:Math.max(original.bounds.minY,Math.min(...points.map(p=>p.y))-margin),maxY:Math.min(original.bounds.maxY,Math.max(...points.map(p=>p.y))+margin)}}}));}
if(process.env.RF_TOP){let merged=true;while(merged){merged=false;outer:for(let i=0;i<regionsForPour.length;i++)for(let j=i+1;j<regionsForPour.length;j++){const a=regionsForPour[i],b=regionsForPour[j];if(a.layer!=='top'||b.layer!=='top')continue;const x=a.bounds,y=b.bounds;if(x.minX<=y.maxX&&y.minX<=x.maxX&&x.minY<=y.maxY&&y.minY<=x.maxY){a.bounds={minX:Math.min(x.minX,y.minX),maxX:Math.max(x.maxX,y.maxX),minY:Math.min(x.minY,y.minY),maxY:Math.max(x.maxY,y.maxY)};regionsForPour.splice(j,1);merged=true;break outer}}}}
const input={regionsForPour,pads};fs.writeFileSync(`attempts/${label}/pour-input.json`,JSON.stringify(input));
await initializeManifoldGeometry();const s=new CopperPourPipelineSolver(input);s.solve();const out=s.getOutput();fs.writeFileSync(`attempts/${label}/pours.json`,JSON.stringify(out.brep_shapes_by_region.map((shapes,i)=>({layer:regionsForPour[i].layer,net:'GND',shapes}))));console.log('pours',out.brep_shapes_by_region.map(s=>s.length));
