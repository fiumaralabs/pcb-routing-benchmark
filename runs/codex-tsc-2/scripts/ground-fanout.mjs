import fs from 'node:fs';
import {FanoutSolver} from '@tscircuit/fanout-solver';
const label=process.argv[2];const input=JSON.parse(fs.readFileSync(`attempts/${label}/rest-input.json`));
const originalConnections=input.connections;
const ground=originalConnections.find(c=>c.name==='GND');
const endpoints=ground.pointsToConnect.filter(p=>!(p.layers??[p.layer]).includes('inner1')&&(!process.env.FILTER_IDS||process.env.FILTER_IDS.split(',').includes(p.pcb_port_id)));
const connections=endpoints.map(p=>({name:`GND__${p.pcb_port_id}`,rootConnectionName:'GND',netConnectionName:'GND',pointsToConnect:[p]}));
const groups=new Map();for(const c of connections){const ref=c.pointsToConnect[0].pcb_port_id.split('_')[0];if(!groups.has(ref))groups.set(ref,[]);groups.get(ref).push(c.name)}
const buses=connections.map(c=>{const p=c.pointsToConnect[0],ref=p.pcb_port_id.split('_')[0],os=input.obstacles.filter(o=>o.componentId===ref&&!o.obstacleId.includes('keepout'));const cx=(Math.min(...os.map(o=>o.center.x-o.width/2))+Math.max(...os.map(o=>o.center.x+o.width/2)))/2,cy=(Math.min(...os.map(o=>o.center.y-o.height/2))+Math.max(...os.map(o=>o.center.y+o.height/2)))/2;const dx=p.x-cx,dy=p.y-cy;const initialDirection=Math.abs(dx)>Math.abs(dy)?(dx>=0?'right':'left'):(dy>=0?'top':'bottom');const dirs=['top','right','bottom','left'];const direction=dirs[(dirs.indexOf(initialDirection)+Number(process.env.DIRECTION_ROTATE??0))%4];return {busId:`ground_${p.pcb_port_id}`,connectionNames:[c.name],direction,termination:{type:'plane',layer:'inner1'},allowedLayers:['top','inner1','bottom']}});
const problem={...input,connections,buses,allowViaInPad:true};delete problem.physicalLayerMap;
const options={buses,...(process.env.UNRESTRICTED?{denseUnrestrictedPlaneRoutingBusIds:buses.map(b=>b.busId),singleLayerPushAndShove:true,singleLayerAdaptiveExits:true}:{}),traceWidth:.1,viaDiameter:Number(process.env.VIA_DIA??.3),viaHoleDiameter:.15,clearance:Number(process.env.CLEARANCE??.135),allowBlindAndBuriedVias:false,allowSameNetMerges:process.env.GROUND_MERGES!=='0',maxLayerCombinations:64};
fs.writeFileSync(`attempts/${label}/fanout-input.json`,JSON.stringify({problem,options}));
const s=new FanoutSolver(problem,options);let start=Date.now(),last=0;
try{while(!s.solved&&!s.failed){s.step();if(Date.now()-last>15000){console.log('fanout',s.progress,((Date.now()-start)/1000).toFixed(1));last=Date.now();}if(Date.now()-start>300000)break;}
fs.writeFileSync(`attempts/${label}/fanout-status.json`,JSON.stringify({solved:s.solved,failed:s.failed,error:s.error,seconds:(Date.now()-start)/1000},null,2));
if(s.solved){const out=s.getOutput();fs.writeFileSync(`attempts/${label}/fanout-output.json`,JSON.stringify(out));console.log('traces',out.fanoutTraces.length,'planeTerminations',out.planeTerminations?.length)}else {console.log('FAILED',s.error);if(s.bestAttempt){fs.writeFileSync(`attempts/${label}/fanout-partial.json`,JSON.stringify({simpleRouteJson:s.bestAttempt.outputSrj,summary:s.bestAttempt.summary,partial:true}));}}
}catch(e){console.error(e);fs.writeFileSync(`attempts/${label}/fanout-error.txt`,e.stack);}
