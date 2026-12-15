import {load,save,measures,elements,solveEdge,padObs,routeId} from './rlib.mjs'
import {verify} from './validate.mjs'
import {getPads,nets} from './board.mjs'
import {goals,buildJob} from './route.mjs'
const input=load(process.argv[2]||'trials/run.json')
let job=buildJob(input,{verbose:true})
for(const t of input.traces)job.accept(t)
let {traces,objs,fail}=job
let missing=goals(input.prefix,input.config).filter(e=>!traces.some(t=>t.link===e.id))
for(let e of missing){
 let opts=[
  {step:.025,width:.1,viaCost:16000,turnCost:2800,hWeight:1.55,reach:1.65,clearance:.084,protect:0,maxIterations:52000},
  {step:.02,width:.1,viaCost:12600,turnCost:2600,hWeight:1.65,reach:2,clearance:.086,protect:0,maxIterations:68000,reverse:true,diag:.04}
 ]
 job.route(e,opts)
}
console.log(fail.length,measures(traces))
save('trials/retry.json',{...input,traces,fail})
