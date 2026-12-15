import {getPads,dist,layers,rf,power} from './board.mjs'
import {load,elements,measures,padObs,point} from './rlib.mjs'
import {geometry} from './validate.mjs'
import {probe} from './plan.mjs'
import {info,linkVia,reach,paired,escape,span} from './breakout.mjs'
const d=load(process.argv[2]||'trials/closer.json'),obj=padObs(d.prefix),o=obj.concat(d.traces.flatMap(elements)),pp=getPads(d.prefix)
let filter=process.argv.slice(3)
let ix=load('trials/islands.json')
if(!filter.length)filter=Object.values(ix).flatMap(arr=>arr.slice(1).flat().map(x=>x.split(':')[0]))
for(let p of pp.filter(p=>filter.includes(point(p)))){
 const v={kind:'via',...p},opts={layer:p.net==='GND'?'inner1':'inner3'},r=probe(p,o,opts)
 const nearby=[...new Set(o.slice(obj.length).filter(q=>geometry(q,v)<1).map(q=>q.net))]
 let causes=[]
 if(!r||r.vip){
  for(const n of nearby){
   const next=probe(p,o.filter(a=>a.kind==='pad'||a.net!==n),opts)
   if(next&&(!r||!next.vip))causes.push(n.split('/').pop()+'@'+next.dist.toFixed(2)+(next.vip?'V':''))
  }
 }
 console.log(point(p),r?(r.vip?'VIP':'OK')+r.dist.toFixed(2):'NO',causes.join(' '),!r&&!causes.length?nearby.map(n=>n.split('/').pop()).join(','):'')
}
