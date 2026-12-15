import {read,write} from './board'
import {verify,traceFeatures,padFeatures} from './clearance'
import {padObs,stats} from './geometry'
import {solvePour} from './pour'
import {SOLVERS} from '@tscircuit/core'
import {PackSolver2} from 'calculate-packing'
const x=read('tscircuit.json'),p=read('packing.json')
const ff=padFeatures(padObs(x.components))
let errorCount=0
for(const t of x.traces){
  const err=verify(t,ff,true)
  if(err){console.log(t.pcb_trace_id,t.connection_name,err);errorCount++}
  ff.push(...traceFeatures(t))
}
const native=await solvePour(x)
const fixed=p.inputs[0].components.filter(s=>s.isStatic).map(s=>s.componentId)
const versions=Object.fromEntries(['tscircuit','@tscircuit/core','@tscircuit/krt-wasm','@tscircuit/fanout-solver','@tscircuit/copper-pour-solver','calculate-packing'].map(name=>[name,read('node_modules/'+name+'/package.json').version]))
const check={initially_fixed:fixed,packing_iterations:p.iterations,versions,core_packer:SOLVERS.PackSolver2===PackSolver2,solver_traces:x.traces.length,clearance_failures:errorCount,fill_regions:x.regions.length,brep_shapes:native.brep_shapes_by_region.map(z=>z.length)}
console.log(check)
if(errorCount||fixed.join()!=='J20')throw new Error('invariant')
write('tmp/check-native.json',check)
write('tmp/solver-pours.json',native.brep_shapes_by_region)
