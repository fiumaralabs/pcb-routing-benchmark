import {load,elements,measures,solveEdge,point,save} from './rlib.mjs';import {getPads,nets,dist,layers,rf,power} from './board.mjs'
import {objects} from './close.mjs';import {verify,geometry} from './validate.mjs';import {clusters,paired,reach,info} from './breakout.mjs'
import {blockers,pairCandidates,trialOptions,localAccess,sweep} from './fabric.mjs'
import {supply} from './setup.mjs'
const args=JSON.parse(process.argv[4]||'{}')
const d=load(process.argv[2]),seed=load(args.seed??'trials/seed2.json')
const pp=getPads(d.prefix),N=nets(pp),short=n=>n.split('/').pop()
d.traces=d.traces.filter((t,i)=>i<seed.traces.length||!args.rerun?.includes(short(t.connection_name)))
const o=blockers(d)
for(let id of args.exits??[]){
 let a=pp.find(p=>point(p)===id)
 let t=a.net==='GND'||power.includes(a.net)?supply(a,o):localAccess(a,o)?.t
 if(!t){console.log('no access',id);continue}
 d.traces.push(t);o.push(...elements(t))
 console.log('tap',id,measures([t]).len)
}
if(args.short){
 for(let n of Object.keys(N).filter(n=>args.short.includes(short(n)))){
  let e=pairCandidates(clusters(pp,d.traces,n))[0]
  if(!e)continue
  let tests=[]
  for(let step of [.025,.02,.0125,.01,.015,.04])for(let clear of [.092,.086,.078,.073,.065,.09]){
   for(let reverse of [false,true])tests.push({width:.1,step,clearance:clear,turnCost:3000,viaCost:50000,reach:1.55,hWeight:1.46,reverse,signalLayers:layers.filter(l=>l!=='inner1'),layerCosts:[1000,1e6,1000,1200,1100,1000],viaMask:'inner1',maxIterations:4900})
  }
  let t=reach(e,o,tests)
  if(t){d.traces.push(t);o.push(...elements(t));console.log('short',e.id,measures([t]))}
  else console.log('no short',e.id)
 }
}
save('trials/prepatch.json',d)
if(!args.halt)sweep(d,{allowed:['top','inner2','inner3','inner4','bottom'],lc:[1000,1e6,1000,1100,1000,1000],verbose:true,...args})
save(process.argv[3],d)
