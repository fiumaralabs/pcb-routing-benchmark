import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {info,linkVia,reach,paired,escape,span,clusters,paths,asPort} from './breakout.mjs'
import {objects,trials,attach} from './close.mjs'
const d=load(process.argv[2]||'trials/branch2.json'),opts=JSON.parse(process.argv[4]||'{}')
const pp=getPads(d.prefix)
const toFree=opts.from??'inner3'
let todo=d.traces.filter(t=>!power.includes(t.connection_name)&&t.connection_name!=='GND'&&elements(t).some(o=>o.kind==='wire'&&o.a.layer===toFree)&&(!opts.names||opts.names.includes(t.connection_name.split('/').pop())))
for(let previous of todo){
 const n=previous.connection_name
 const rest=d.traces.filter(t=>t!==previous)
 const points=pp.concat(rest.filter(t=>t.connection_name===n).flatMap(t=>elements(t)).filter(p=>p.kind==='via').map(v=>asPort(v,n)))
 let [a,b]=previous.link.split(' ~ ').map(id=>points.find(p=>p.id===id))
 if(!a||!b)continue
 let e=paired(a,b)
 const allow=opts.layers??['top','inner2','inner4','bottom']
 const lc=layers.map(l=>allow.includes(l)?(l==='inner4'?1060:1000):1e6)
 let tests=trials(e,{four:true}).map(s=>({...s,viaMask:'inner1',signalLayers:allow,layerCosts:lc,viaCost:50000}))
 const t=reach(e,objects({...d,traces:rest}),tests.slice(0,opts.limit??6))
 if(t){d.traces[d.traces.indexOf(previous)]=t;console.log('OK',n,measures([t]))}
 else console.log('FAILED',n)
}
info(d)
save(process.argv[3]||'trials/separate.json',d)
