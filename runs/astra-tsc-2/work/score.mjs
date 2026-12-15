import {load,elements,measures,padObs,point,makePoint} from './rlib.mjs';import {getPads,nets,dist,layers,rf,power,mst} from './board.mjs'
import {objects} from './close.mjs';import {verify,geometry} from './validate.mjs'
export function scan(ts){
 let acute=0,right=0,tiny=0,viaPos=0,corner=0,large=0
 const prev=[]
 let len=0,nv=0,seg=0
 for(let t of ts){
  let a
  for(let s of elements(t)){
    if(s.kind==='via'){a=null;nv++;continue}
    const l=dist(s.a,s.b)
    if(l<.10001)tiny++
    if(l>1.5)large++
    len+=l;seg++
    if(a){
     corner++
     let value=((s.b.x-s.a.x)*(a.b.x-a.a.x)+(s.b.y-s.a.y)*(a.b.y-a.a.y))/(l*dist(a.a,a.b))
     if(value<-.01)acute++
     else if(value<.01)right++
    }
    a=s
  }
 }
 return {len:+len.toFixed(5),nv,seg,corner,acute,right,tiny,large}
}
export function netScores(d){
 let pp=getPads(d.prefix),N=nets(pp),obj=padObs(d.prefix),ts=d.traces
 const vd=ts.flatMap(t=>elements(t)).filter(p=>p.kind==='via').map(q=>Math.min(...obj.filter(o=>o.kind==='pad').map(o=>geometry(o,q))))
 let scores=[]
 for(let [n,p] of Object.entries(N)){
  if(p.length<2)continue
  let tt=ts.filter(t=>t.connection_name===n)
  let m=scan(tt),direct=mst(p.map(makePoint)).reduce((a,e)=>a+e.d,0)
  let minV=p.some(p=>p.drill)?1:2
  let cost=(m.len-direct)*1.3+Math.max(0,m.nv-minV)*3+m.corner*.3+m.right*.75+m.acute*3+m.tiny*.3
  scores.push({n,short:n.split('/').pop(),...m,direct:+direct.toFixed(2),cost:+cost.toFixed(2)})
 }
 return {summary:{...scan(ts),minVia:Math.min(...vd),tight:vd.filter(v=>v<.15).length},scores:scores.sort((a,b)=>b.cost-a.cost)}
}
if(process.argv[1]?.endsWith('/score.mjs')) {
 const d=load(process.argv[2]||'trials/b6.json')
 let {summary,scores}=netScores(d)
 console.log(summary)
 for(let s of scores.filter(s=>process.argv.length<4||process.argv.slice(3).some(k=>s.n.includes(k))).slice(0,22))console.log(s.short,s.len,s.direct,s.nv,s.corner,s.acute,s.right,s.tiny,s.cost)
}
