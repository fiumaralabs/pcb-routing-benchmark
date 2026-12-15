import fs from 'node:fs';
import { AutoroutingPipelineSolver11_Simplification } from '@tscircuit/capacity-autorouter';
const label=process.argv[2]||'balanced8',source=process.argv[3]||'five-ground1',dest=process.argv[4]||'simplified1',dir=`attempts/${label}/${dest}`;fs.mkdirSync(dir,{recursive:true});
const input=JSON.parse(fs.readFileSync(`attempts/${label}/${source}/route-output.json`,'utf8'));
const solver=new AutoroutingPipelineSolver11_Simplification(input,{iterations:1,enableCrossingViaReduction:false,enableVertexShortcuts:false});const start=Date.now();let last=0;
try{while(!solver.solved&&!solver.failed){solver.step();if(Date.now()-last>15000){last=Date.now();console.log({seconds:(Date.now()-start)/1000,iterations:solver.iterations})}if(Date.now()-start>600000)throw Error('Simplification exceeded ten minutes');}if(solver.failed)throw Error(solver.error);fs.writeFileSync(`${dir}/route-output.json`,JSON.stringify(solver.getOutputSimpleRouteJson(),null,2));}catch(e){console.error(e.stack)}
fs.writeFileSync(`${dir}/status.json`,JSON.stringify({solved:solver.solved,failed:solver.failed,error:solver.error,seconds:(Date.now()-start)/1000},null,2));console.log({solved:solver.solved,failed:solver.failed,error:solver.error,seconds:(Date.now()-start)/1000});
