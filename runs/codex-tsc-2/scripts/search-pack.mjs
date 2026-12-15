import {spawnSync} from 'node:child_process';import fs from 'node:fs';
const parts=JSON.parse(fs.readFileSync('input-geometry.json'));const rf=JSON.parse(fs.readFileSync('hardware/c1/c1.kicad_pro')).net_settings.netclass_patterns.filter(n=>n.netclass==='RF50').map(n=>n.pattern);let ix=0,results=[];
const tails=['J2,U8,U10,J10','U8,U10,J10,J2','U10,J10,U8,J2','J2,U10,J10,U8'];
for(const first of ['GROUP0,GROUP1','GROUP1,GROUP0'])for(const tail of tails)for(const gap of [.005,.02,.04]){
 const label=`search${++ix}`;const start=Date.now();const run=spawnSync(process.execPath,['scripts/pack-groups.mjs',label,String(gap)],{cwd:process.cwd(),env:{...process.env,KEEPIN:'1',GROUPS_SPEC:'U3,J1;U5,L4,C40,L5,C41,L6',PACK_FIRST:`${first},${tail}`},encoding:'utf8',timeout:90000});fs.writeFileSync(`logs/${label}.log`,run.stdout+run.stderr);
 let status;try{status=JSON.parse(fs.readFileSync(`attempts/${label}/status.json`))}catch{continue}let result={label,gap,order:`${first},${tail}`,...status};
 if(status.solved&&status.placed===77){const pos=JSON.parse(fs.readFileSync(`attempts/${label}/placement.json`));const nets=Object.fromEntries(rf.map(n=>[n,[]]));for(const f of parts){const q=pos.find(p=>p.componentId===f.ref);if(!q)continue;const a=q.ccwRotationOffset*Math.PI/180;for(const p of f.pads)if(nets[p.net])nets[p.net].push({x:q.center.x+p.offset.x*Math.cos(a)-p.offset.y*Math.sin(a),y:q.center.y+p.offset.x*Math.sin(a)+p.offset.y*Math.cos(a)});}
 result.distances={};for(const [n,ps] of Object.entries(nets)){const rest=ps.slice(1),tree=[ps[0]];let sum=0;while(rest.length){let best=Infinity,bi;for(let i=0;i<rest.length;i++)for(const p of tree){const d=Math.hypot(rest[i].x-p.x,rest[i].y-p.y);if(d<best){best=d;bi=i}}sum+=best;tree.push(rest.splice(bi,1)[0])}result.distances[n.split('/').at(-1)]=sum}
 const ds=Object.values(result.distances);result.score=ds.reduce((a,b)=>a+b,0)+Math.max(...ds)*2;
 }
 results.push(result);fs.writeFileSync('attempts/placement-search.json',JSON.stringify(results,null,2));console.log(label,status.placed,result.score?.toFixed(2),((Date.now()-start)/1000).toFixed(1),flush());
}
function flush(){return ''}
console.log('BEST',results.filter(r=>r.score!==undefined).sort((a,b)=>a.score-b.score).slice(0,5));
