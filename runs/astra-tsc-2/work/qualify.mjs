import {load,elements,measures,point,save} from './rlib.mjs';import {getPads,nets,dist,layers,rf,power} from './board.mjs'
import {blockers} from './fabric.mjs'
import {verify,geometry} from './validate.mjs'
let a=load(process.argv[2]||'trials/m5.json'),b=load(process.argv[3]||'trials/m6.json')
let useNew=new Set((process.argv[5]||'').split(','))
let accepted=b.traces.filter((t,i)=>{
 const was=a.traces[i]
 if(t.link!==was.link)throw Error('not alternate solves of same connection')
 if(JSON.stringify(was)===JSON.stringify(t))return true
 if(useNew.has(t.connection_name.split('/').pop()))return true
 let cuts=tt=>elements(tt).filter(s=>s.kind==='wire'&&s.a.layer==='inner3').reduce((n,s)=>n+dist(s.a,s.b),0)
 return cuts(t)<=cuts(was)+.4
})
let skipped=b.traces.filter(t=>!accepted.includes(t))
let results=[]
for(let t of skipped){
 let prev=a.traces[b.traces.indexOf(t)]
 let check=verify(prev,blockers({...b,traces:accepted.concat(results)}),{viaEdge:.125,signalLayers:layers})
 if(!check.length){results.push(prev);console.log('protected supply plane',t.connection_name)}
 else {results.push(t);console.log('conflict',check[0])}
}
let d={...a,traces:b.traces.map(t=>skipped.includes(t)?results[skipped.indexOf(t)]:t)}
console.log(measures(d.traces));save(process.argv[4]||'trials/m7.json',d)
