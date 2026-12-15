import {load,elements,measures,solveEdge,point,save,isEdge} from './rlib.mjs';import {getPads,nets,dist,layers,rf,power} from './board.mjs'
import {objects} from './close.mjs';import {verify,geometry} from './validate.mjs';import {clusters,paired,reach,info,asPort} from './breakout.mjs'
import {blockers,pairCandidates,trialOptions,localAccess,sweep} from './fabric.mjs'
import {scan,netScores} from './score.mjs'
export function overlaps(d){
 const wires=d.traces.flatMap((t,i)=>elements(t).filter(p=>p.kind==='wire').map(p=>({...p,idx:i})))
 let result=[]
 for(let i=0;i<wires.length;i++){
  const p=wires[i]
  for(let j=0;j<i;j++){
   const q=wires[j]
   if(q.idx===p.idx||p.net!==q.net||p.a.layer!==q.a.layer)continue
   if(geometry(p,q)>.0001)continue
   let dx=p.b.x-p.a.x,dy=p.b.y-p.a.y
   const l=dist(p.a,p.b)
   let length=0
   if(Math.abs(dx*(q.b.y-q.a.y)-dy*(q.b.x-q.a.x))<.00001){
    const ts=[q.a,q.b].map(r=>((r.x-p.a.x)*dx+(r.y-p.a.y)*dy)/l)
    length=Math.min(l,Math.max(...ts))-Math.max(0,Math.min(...ts))
   }
   if(length>.005)result.push({n:p.net,ids:[p.idx,q.idx],length:+length.toFixed(5)})
  }
 }
 return result
}
let d=load(process.argv[2]||'trials/m1.json')
console.log('overlaps',overlaps(d))
const pp=getPads(d.prefix)
let o=blockers(d)
for(let t of d.traces){
 let landIds=t.link.split(' ~ ').filter(id=>id.includes('land@'))
 for(let id of landIds)if(!o.some(p=>p.kind==='via'&&asPort(p,p.net).id===id))console.log('check link',t.link)
}
if(process.argv[3]){
 const ref=load(process.argv[4]||'trials/rf2.json')
 for(let n of Object.keys(nets(pp))){
  if(n==='GND'||power.includes(n)||clusters(pp,d.traces,n).length<2)continue
  let old=ref.traces.filter(t=>t.connection_name===n)
  let newBoard={...d,traces:d.traces.filter(t=>t.connection_name!==n)}
  console.log('try previous solve',n)
  let valid=true
  for(let t of old){
    if(verify(t,objects(newBoard),{viaEdge:.125,signalLayers:layers}).length>0){valid=false;break}
    newBoard.traces.push(t)
  }
  if(valid)d.traces=newBoard.traces
  else console.log('blocked')
 }
 info(d)
 save(process.argv[3],d)
}
