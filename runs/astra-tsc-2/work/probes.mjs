import {load,elements,measures,solveEdge,padObs,point} from './rlib.mjs'
import {getPads,nets} from './board.mjs'
import {verify} from './validate.mjs'
import {tap} from './route.mjs'
import {probe} from './plan.mjs'
let p=load(process.argv[2]||'trials/auto.json'),o=padObs(p.prefix),pp=getPads(p.prefix)
for(let t of p.traces)o.push(...elements(t))
for(let e of p.fail){
 for(let pid of e.id.split(' ~ ')){
   let a=pp.find(q=>q.id===pid)
   if(!a||a.ref==='J20')continue
   let r=probe(a,o)
   console.log(point(a),a.net.split('/').pop(),r?[r.v.x,r.v.y,r.vip,r.settings.step,r.settings.clearance]:false)
 }
}
