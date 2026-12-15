import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts} from './route.mjs'
import {localGroups,populate,reservations,probe} from './plan.mjs'
for(let name of process.argv.slice(2)){
 const p=load(name),job=buildJob(p)
 let {early,rest}=localGroups(p)
 populate(job,early)
 for(let order of ['straight','reverse','odd','even']){
  let plans=reservations(job,rest,{order})
  console.log(name,order,plans.filter(p=>p.vip).map(p=>p.id.split(':')[0]).join(' '))
 }
}
