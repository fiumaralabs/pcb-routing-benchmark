import fs from 'node:fs';
const src=process.argv[2],dest=process.argv[3];
const base=JSON.parse(fs.readFileSync(`attempts/${src}/rest-input.json`)),old=JSON.parse(fs.readFileSync(`attempts/${src}/rest-output.json`));
const names=[...new Set(JSON.parse(fs.readFileSync('input-geometry.json')).flatMap(f=>f.pads.map(p=>p.net)).filter(Boolean))].sort((a,b)=>b.length-a.length);
const net=n=>names.find(k=>n===k||n.startsWith(k+'_'))??n;
const errorNets=new Set();if(process.env.ALL_ERRORS){const d=JSON.parse(fs.readFileSync(`attempts/${src}/eval/drc-all-track-errors.json`));for(const v of d.violations.filter(v=>v.severity==='error'))for(const i of v.items){if(i.description.startsWith('Via ')||(i.description.startsWith('Track ')&&v.items.some(j=>j.description.startsWith('Pad ')))){const n=i.description.match(/\[([^\]]+)\]/)?.[1];if(n&&n!=='GND')errorNets.add(n);}}}
const connections=base.connections.filter(c=>process.env.ALL_ERRORS?errorNets.has(c.name):process.env.NET_REGEX?new RegExp(process.env.NET_REGEX).test(c.name):c.name.includes(process.env.NET_FILTER??'HOST_RESET_IC')),rip=new Set(connections.map(c=>c.name));
const traces=old.traces.filter(t=>net(t.connection_name)!=='GND'&&!rip.has(net(t.connection_name))).map(t=>({...t,isFixed:true}));
const obstacles=base.obstacles.filter(o=>!o.obstacleId?.startsWith('fanout-via:'));
const rf=new Set(JSON.parse(fs.readFileSync('hardware/c1/c1.kicad_pro')).net_settings.netclass_patterns.filter(n=>n.netclass==='RF50').map(n=>n.pattern));
for(const t of traces.filter(t=>rf.has(net(t.connection_name)))){let prev;for(const p of t.route){if(p.route_type==='wire'&&prev&&prev.layer===p.layer){const dx=p.x-prev.x,dy=p.y-prev.y;obstacles.push({type:'rect',obstacleId:`rf_constraint_${obstacles.length}`,center:{x:(prev.x+p.x)/2,y:(prev.y+p.y)/2},width:Math.hypot(dx,dy)+prev.width+.1,height:prev.width+.1,ccwRotationDegrees:Math.atan2(dy,dx)*180/Math.PI,layers:['top'],pourLayers:[],connectedTo:[net(t.connection_name)]});}prev=p.route_type==='wire'?p:undefined;}}
const input={...base,connections,traces,obstacles,allowViaInPad:true,defaultObstacleMargin:Number(process.env.SIGNAL_CLEARANCE??.1),minTraceToPadEdgeClearance:Number(process.env.SIGNAL_CLEARANCE??.1),minViaEdgeToPadEdgeClearance:.126};
fs.mkdirSync(`attempts/${dest}`,{recursive:true});fs.copyFileSync(`attempts/${src}/placement.json`,`attempts/${dest}/placement.json`);fs.writeFileSync(`attempts/${dest}/rest-input.json`,JSON.stringify(input));
console.log('Native reroute input',connections.length,'connections',traces.length,'fixed traces');
