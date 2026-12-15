import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
const label=process.argv[2];
function run(command,args,name,extra={}){const fd=fs.openSync(`logs/${label}-${name}.log`,'w');const r=spawnSync(command,args,{env:{...process.env,...extra},stdio:['ignore',fd,fd]});fs.closeSync(fd);if(r.status!==0)throw Error(`${name} exited ${r.status}`);}
const options={KEEPOUTS:'1',POUR_GND:'1',INSET_PORTS:'1',CONSERVATIVE:'1',CLEARANCE:'.151'};
run(process.execPath,['scripts/route.mjs',label,'rf','9'],'rf',options);
run(process.execPath,['scripts/route.mjs',label,'rest','7'],'input',{...options,BUILD_ONLY:'1'});
run('bun',['scripts/ground-fanout.mjs',label],'fanout',{CLEARANCE:'.151'});
if(!fs.existsSync(`attempts/${label}/fanout-output.json`)){
 if(!fs.existsSync(`attempts/${label}/fanout-partial.json`))throw Error('No native fanout output');
 fs.copyFileSync(`attempts/${label}/fanout-partial.json`,`attempts/${label}/fanout-output.json`);
}
run(process.execPath,['scripts/make-plane-problem.mjs',label,label+'ground'],'plane');
run(process.execPath,['scripts/reserve-ground-plane.mjs',label+'ground',label+'g'],'reserve');
run(process.execPath,['scripts/route-from-input.mjs',label+'g','7'],'route');
const r=spawnSync(process.execPath,['scripts/evaluate.mjs',label+'g'],{stdio:'inherit'});if(r.status!==0)process.exit(r.status);
