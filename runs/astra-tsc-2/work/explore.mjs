import {load,elements,measures,solveEdge,point,makePoint} from './rlib.mjs';import {getPads,nets,dist,layers} from './board.mjs'
import {objects} from './close.mjs';import {verify,geometry} from './validate.mjs';import {clusters,paired,reach,info} from './breakout.mjs'
import {blockers,pairCandidates,trialOptions,localAccess} from './fabric.mjs'
let d=load(process.argv[2]),n=process.argv[3],pp=getPads(d.prefix),o=blockers(d),N=nets(pp),name=Object.keys(N).find(k=>k.split('/').pop()===n),gr=clusters(pp,d.traces,name)
let pairs=pairCandidates(gr);let e=pairs[0]
if(!e)process.exit()
console.log('pair',e.id,e.d)
for(const a of [e.a,e.b]){
 const via={...a,kind:'via'}
 const close=o.filter(p=>geometry(p,via)<.65&&p.net!==a.net)
 console.log(a.ref,makePoint(a),[...new Set(close.map(s=>s.net?.split('/').pop()+'@'+geometry(s,via).toFixed(2)+'/'+(s.kind==='wire'?s.a.layer:s.kind)))].join(' '))
}
let trial={allowed:['top','inner2','inner3','inner4','bottom'],lc:[1000,1e6,1000,1000,1000,1000],maxIterations:32000,depth:3}
let cfg={...trial,...JSON.parse(process.argv[4]||'{}')}
let aa=localAccess(e.a,o),bb=localAccess(e.b,o)
if(!aa||!bb)console.log('ACCESS MISSING',!aa,!bb)
if(aa&&bb&&(!e.a.fromVia||!e.b.fromVia)){let q=paired(aa.port,bb.port);e=q;o=o.concat(aa.els??[],bb.els??[])}
let tests=trialOptions(e,cfg)
for(let s of tests){
 let {t,error}=solveEdge(e,o,s)
 console.log(e.id,s.step,t?[measures([t]),verify(t,o,{viaEdge:.125,signalLayers:cfg.allowed})[0],t.route.map(p=>p.layer).filter((l,i,a)=>i===0||l!==a[i-1])]:error.slice(0,320))
 if(t&&!verify(t,o,{viaEdge:.125,signalLayers:cfg.allowed}).length)break
}
