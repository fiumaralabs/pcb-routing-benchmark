import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {verify,geometry} from './validate.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts} from './route.mjs'
import {localGroups,populate,reservations,probe} from './plan.mjs'
import {info,linkVia,reach,paired,escape,span,clusters,paths,asPort} from './breakout.mjs'
export function trials(e,options={}){
 const prefer=options.prefer??'inner3'
 const extra=options.four
 const signalLayers=['top','inner2','inner3','bottom'].concat(extra?['inner4']:[])
 const layerCosts=layers.map(l=>!signalLayers.includes(l)?1e6:l===prefer?1000:l==='inner4'?1300:1050)
 const reverse=e.a.fromVia||isEdge(e.a)
 const base={width:.1,step:.04,viaCost:29000,turnCost:4100,reach:3.0,clearance:.092,hWeight:1.55,layerCosts,protect:.14,signalLayers,reverse,viaMask:extra?'inner1':'inner4',maxIterations:49000}
 return [
  base,
  {...base,step:.05,reverse:!reverse,turnCost:4600,protect:.127,clearance:.08},
  {...base,step:.025,reverse,turnCost:3300,protect:.127,diag:.05,clearance:.078,maxIterations:67000},
  {...base,protect:0,turnCost:3300,step:.04,diag:.04,clearance:.084,viaCost:19500},
  {...base,protect:0,turnCost:2300,step:.025,diag:.04,clearance:.074,reverse:!reverse,viaCost:21500,maxIterations:74000},
  {...base,protect:0,turnCost:2600,step:.02,diag:.03,clearance:.066,reverse,viaCost:20500,maxIterations:130000},
  {...base,protect:0,turnCost:3100,step:.025,diag:.04,clearance:.077,reverse,viaCost:28500,maxIterations:160000,hWeight:1.23,reach:5}
 ]
}
export const objects=d=>padObs(d.prefix).concat(d.traces.flatMap(elements))
export function method(e,obs,opts={}){
 const tests=trials(e,opts)
 const log=opts.log??false
 let t=reach(e,obs,tests.slice(0,3),log)
 if(t)return [t]
 let r=linkVia(e.a,e.b,obs,{trials:tests,log})
 if(r)return r.traces
 t=reach(e,obs,tests.slice(3),log)
 if(t)return [t]
}
export function attach(d,n,opts={}){
 const pp=getPads(d.prefix)
 const obj=objects(d)
 for(let step=0;step<40;step++){
  let gr=clusters(pp,d.traces,n)
  if(gr.length<2)return true
  const pairs=gr.flatMap((g,i)=>gr.slice(i+1).flatMap(h=>paths(g,h)))
  pairs.sort((a,b)=>a.d-b.d)
  let r
  let tic=Date.now()
  for(let e of (gr.length>2?pairs:paths(gr[0],gr[1])).slice(0,opts.pairs??4)){
    if(opts.log)console.log(n,e.id)
    r=method(e,obj,opts)
    if(r)break
  }
  if(!r)return false
  console.log('connected',n,measures(r),Date.now()-tic)
  for(const t of r){d.traces.push(t);obj.push(...elements(t))}
 }
}
if(process.argv[1]?.endsWith('/close.mjs')){
 const d=load(process.argv[2]||'trials/more.json'),opts=JSON.parse(process.argv[4]||'{}')
 const pp=getPads(d.prefix)
 const signals=Object.keys(nets(pp)).filter(n=>n&&n!=='GND'&&!power.includes(n)&&!rf.has(n))
 const remove=signals.filter(n=>opts.remove?.includes(n.split('/').pop()))
 d.traces=d.traces.filter(t=>!remove.includes(t.connection_name))
 info(d)
 for(const n of signals.filter(n=>!remove.includes(n)).concat(remove))if(!attach(d,n,opts))console.log('FAILED',n)
 info(d)
 save(process.argv[3]||'trials/closer.json',d)
}
