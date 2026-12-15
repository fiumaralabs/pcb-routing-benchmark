import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {info,linkVia,reach,paired,escape,span,clusters,paths,asPort} from './breakout.mjs'
import {objects,trials,attach} from './close.mjs'
let d=load(process.argv[2]||'trials/branch2.json'),ix=load(process.argv[3]||'trials/sep1-opens.json'),opts=JSON.parse(process.argv[5]||'{}')
const pp=getPads(d.prefix)
for(let [n,gr] of Object.entries(ix)){
 let wired=clusters(pp,d.traces,n)
 let matches=g=>wired.filter(h=>h.some(q=>g.includes(q.id))).flat()
 const target=matches(gr[0])
 for(let group of gr.slice(1)){
  const src=matches(group)
  let pairs=paths(src,target).sort((a,b)=>(a.d+3*(!a.a.fromVia+!a.b.fromVia))-(b.d+3*(!b.a.fromVia+!b.b.fromVia)))
  let ok=false
  for(let e of pairs.slice(0,8)){
   let tests=trials(e,{four:true}).map(s=>({...s,viaCost:65000,turnCost:4300,signalLayers:['top','inner2','inner3','inner4','bottom'],layerCosts:[1000,1e6,1100,1000,1100,1100],maxIterations:42000,reach:2.5}))
   let top=[{...tests[0],step:.04,width:.19},{...tests[0],step:.025,width:.143,clearance:.092}]
   let t=reach(e,objects(d),[...top,...tests.slice(0,4)],opts.log)
   if(t){d.traces.push(t);console.log('OK',n,e.id,measures([t]),t.route.map(p=>p.layer).filter((l,i,a)=>i===0||l!==a[i-1]));ok=true;break}
   console.log('MISS',e.id)
  }
  if(!ok)console.log('FAILED',n,group)
 }
}
info(d)
save(process.argv[4]||'trials/stable.json',d)
