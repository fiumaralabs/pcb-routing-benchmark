import fs from 'node:fs';
const src=process.argv[2],dest=process.argv[3];const f=JSON.parse(fs.readFileSync(`attempts/${src}/fanout-output.json`));const s=JSON.parse(fs.readFileSync(`attempts/${src}/rest-input.json`));
for(const t of f.simpleRouteJson.traces)if(t.connection_name.startsWith('GND__'))t.connection_name='GND';for(const o of f.simpleRouteJson.obstacles)if(o.connectedTo.some(n=>n.startsWith('GND__')))o.connectedTo.unshift('GND');
s.connections=s.connections.filter(c=>c.name!=='GND');s.traces=f.simpleRouteJson.traces.map(t=>({...t,isFixed:true}));s.obstacles=f.simpleRouteJson.obstacles;s.buses=[];
fs.mkdirSync(`attempts/${dest}`,{recursive:true});fs.copyFileSync(`attempts/${src}/placement.json`,`attempts/${dest}/placement.json`);fs.writeFileSync(`attempts/${dest}/rest-input.json`,JSON.stringify(s));fs.writeFileSync(`attempts/${dest}/fanout-copper.json`,JSON.stringify(s));
