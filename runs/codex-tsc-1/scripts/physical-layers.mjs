import fs from 'node:fs';
const path=process.argv[2],input=JSON.parse(fs.readFileSync(process.argv[3],'utf8')),srj=JSON.parse(fs.readFileSync(path,'utf8')),map=input.physicalLayerMap;
for(const t of srj.traces||[])for(const q of t.route){if(q.layer)q.layer=map[q.layer];if(q.from_layer)q.from_layer=map[q.from_layer];if(q.to_layer)q.to_layer=map[q.to_layer];if(q.layers)q.layers=['top','inner1','inner2','inner3','inner4','bottom']}
for(const o of srj.obstacles||[])o.layers=o.layers.map(l=>map[l]);
for(const c of srj.connections||[])for(const p of c.pointsToConnect){if(p.layer)p.layer=map[p.layer];if(p.layers)p.layers=p.layers.map(l=>map[l])}
srj.layerCount=6;srj.routingLayerMap=map;fs.writeFileSync(path.replace('.json','-physical.json'),JSON.stringify(srj,null,2));
