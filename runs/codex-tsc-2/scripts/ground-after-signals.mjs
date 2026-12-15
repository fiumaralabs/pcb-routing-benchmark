import fs from 'node:fs';
const src=process.argv[2],dest=process.argv[3],base=process.argv[4]??'edge9';const s=JSON.parse(fs.readFileSync(`attempts/${src}/rest-output.json`));const original=JSON.parse(fs.readFileSync(`attempts/${base}/rest-input.json`));
const map=s.physicalLayerMap??{};const traces=structuredClone(s.traces);for(const t of traces){t.isFixed=true;for(const p of t.route){if(p.route_type==='wire')p.layer=map[p.layer]??p.layer;else {if(p.from_layer)p.from_layer=map[p.from_layer]??p.from_layer;if(p.to_layer)p.to_layer=map[p.to_layer]??p.to_layer;if(p.layers)p.layers=p.layers.map(l=>map[l]??l);}}}
const input={...original,layerCount:6,traces,allowViaInPad:true};delete input.physicalLayerMap;
fs.mkdirSync(`attempts/${dest}`,{recursive:true});fs.copyFileSync(`attempts/${src}/placement.json`,`attempts/${dest}/placement.json`);fs.writeFileSync(`attempts/${dest}/rest-input.json`,JSON.stringify(input));
