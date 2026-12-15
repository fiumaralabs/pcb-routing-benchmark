import fs from 'node:fs';
import crypto from 'node:crypto';
import {spawnSync} from 'node:child_process';
const src=process.argv[2],seen=new Set();
const files=fs.readdirSync(`attempts/${src}/checkpoints`).filter(f=>f.endsWith('.json')).sort((a,b)=>parseInt(a)-parseInt(b));
let count=0;
for(const file of files){
 const bytes=fs.readFileSync(`attempts/${src}/checkpoints/${file}`),hash=crypto.createHash('sha256').update(bytes).digest('hex');if(seen.has(hash))continue;seen.add(hash);
 const label=`${src}c${parseInt(file)}`;fs.mkdirSync(`attempts/${label}`,{recursive:true});
 for(const f of ['placement.json','rest-input.json'])fs.copyFileSync(`attempts/${src}/${f}`,`attempts/${label}/${f}`);
 fs.writeFileSync(`attempts/${label}/rest-output.json`,bytes);
 const r=spawnSync(process.execPath,['scripts/evaluate.mjs',label],{stdio:'inherit'});if(r.status!==0)continue;
 const fd=fs.openSync(`logs/${label}-full-drc.log`,'w');spawnSync('kicad-cli',['pcb','drc',`attempts/${label}/eval/c1.kicad_pcb`,'--severity-all','--schematic-parity','--all-track-errors','--format','json','--output',`attempts/${label}/eval/drc-all-track-errors.json`],{stdio:['ignore',fd,fd]});fs.closeSync(fd);
 count++;if(count>=Number(process.env.CHECKPOINT_LIMIT??6))break;
}
