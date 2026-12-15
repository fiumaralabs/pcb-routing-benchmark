import fs from 'node:fs';
const src=process.argv[2],dest=process.argv[3];const s=JSON.parse(fs.readFileSync(`attempts/${src}/rest-input.json`));
const toLogical={top:'top',inner2:'inner1',inner3:'inner2',inner4:'inner3',bottom:'bottom'};
function layers(ls){return ls.filter(l=>l!=='inner1').map(l=>toLogical[l]);}
s.layerCount=5;s.physicalLayerMap={top:'top',inner1:'inner2',inner2:'inner3',inner3:'inner4',bottom:'bottom'};
for(const o of s.obstacles)o.layers=layers(o.layers);
for(const c of s.connections)for(const p of c.pointsToConnect){if(p.layers)p.layers=layers(p.layers);else p.layer=toLogical[p.layer];}
// Plane fanouts end with a via and a zero-length point on In1. Through barrels
// are physically unchanged when their logical travel endpoint is B.Cu.
for(const t of s.traces)for(const p of t.route){if(p.route_type==='wire')p.layer=p.layer==='inner1'?'bottom':toLogical[p.layer];else if(p.route_type==='via'){p.from_layer=p.from_layer==='inner1'?'bottom':toLogical[p.from_layer];p.to_layer=p.to_layer==='inner1'?'bottom':toLogical[p.to_layer];if(p.layers)p.layers=layers(p.layers);}}
for(const o of s.obstacles){const zs=o.layers.map(l=>['top','inner1','inner2','inner3','bottom'].indexOf(l));if(o.zLayers)o.zLayers=zs;if(o.__zLayers)o.__zLayers=zs;}
for(const t of s.traces)for(let i=0;i<t.route.length;i++){const p=t.route[i];if(p.route_type==='via'&&p.from_layer===p.to_layer){const end=t.route[i+1];if(i!==t.route.length-2||end.route_type!=='wire'||end.x!==p.x||end.y!==p.y)throw Error('Collapsed via is not a plane-termination endpoint');p.to_layer=p.from_layer==='bottom'?'top':'bottom';end.layer=p.to_layer;}}
fs.mkdirSync(`attempts/${dest}`,{recursive:true});fs.copyFileSync(`attempts/${src}/placement.json`,`attempts/${dest}/placement.json`);fs.writeFileSync(`attempts/${dest}/rest-input.json`,JSON.stringify(s));
