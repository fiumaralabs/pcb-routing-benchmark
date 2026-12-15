import {Worker,isMainThread,workerData,parentPort} from 'node:worker_threads'
import {solve} from './place.mjs'
import {inspect} from './show.mjs'
import {parts,getPads,rectOf,dist,mst,nets,rf,power,round} from './board.mjs'
import fs from 'node:fs'
const nworkers=Number(process.env.N??6)
const name=process.argv[2]||'s'
let randSeed=Number(process.argv[4]||91)
const random=()=>{randSeed=Math.imul(randSeed,1664525)+1013904223>>>0;return randSeed/4294967296}
const choice=arr=>arr[Math.floor(random()*arr.length)]
function orders(){
 const filters=choice(['L4 L5 L6 J2 Y1','Y1 L4 L5 L6 J2','L4 L5 L6 Y1 J2','L4 L5 L6 J2 Y1'])
 const core=choice(['U8 '+filters+' Y2','Y2 U8 '+filters,filters+' Y2 U8',filters+' U8 Y2','Y2 '+filters+' U8'])
 const power=choice(['C2 C3 U1 L1','U1 L1 C2 C3','C2 C3 U1 L1','C1 C4 C2 C3 U1 L1'])
 const io=choice(['U10 J10 '+power,power+' U10 J10'])
 return 'U3 U5 J1 '+core+' '+io
}
function randomSettings(){
 const [gnd,initmethod,useBottom]=choice([[5,1,true],[5,1,true],[5,2,true],[1,2,false],[3,1,false],[5,1,true]])
 const [host,fast]=choice([[false,2],[false,2],[false,3],[1,true],[1,2],[false,false],[false,true]])
 return {first:orders(),gnd,initmethod,useBottom,host,fast,initgap:choice([2.1,2.44,2.55,2.65,2.78,1.56,1.9]),gndhost:choice([true,2,2,false]),hostgap:choice([.15,.84,.96,1.05,1.18,1.46,1.56]),hostmethod:choice([0,1,1,2]),local:true,retry:true,limit:19,sw:true,buck:choice([1,1,2,3]),gnss:choice([false,false,true]),safeJ:choice([false,true,true]),gap:choice([.02,.04,.06,.08]),method:choice([1,1,1,2,0]),corners:choice([true,false,false])}
}
function score(sol){
 let sc=inspect(sol.prefix)
 let pads=getPads(sol.prefix),N=nets(pads)
 const D=(i,j)=>{let a=pads.find(p=>p.ref+'.'+p.number===i),b=pads.find(p=>p.ref+'.'+p.number===j);return a&&b?dist(a,b):50}
 sc.SW=round(D('U1.5','L1.1'))
 sc.buck=round(D('U1.2','C8.1')+D('U1.6','C9.1')+D('L1.2','C9.1'))
 sc.dc=round(D('U5.46','L3.1'))
 sc.lte=round(D('J1.1','U3.35'))
 sc.gps=round(D('J10.1','U10.B9'))
 sc.host=round(D('U5.31','L4.1'))
 sc.gnd=round(D('U1.1','C8.2'))
 const v=sc.rf*6+sc.xtal*4+sc.pwr*.45+sc.signals*.35+sc.flash*.9+sc.cap*1.7+sc.rfMax*9+sc.overlap*1e4+sc.SW*8+sc.host*10+sc.buck*1.5+sc.dc*2.5+sc.med*6+sc.max*2+(sol.failed?(90-sol.prefix.length)*300:0)
 return {sc,v}
}
if(isMainThread){
 let jobs=process.argv[3]?.endsWith('.json')?JSON.parse(fs.readFileSync(process.argv[3])):Array.from({length:Number(process.argv[3]||24)},()=>randomSettings())
 let arr=[],now=0,start=Date.now()
 await Promise.all(Array.from({length:Math.min(nworkers,jobs.length)},()=>new Promise((resolve,reject)=>{
  const w=new Worker(new URL(import.meta.url),{workerData:true})
  const next=()=>{if(now<jobs.length){const i=now++;w.postMessage({id:'trials/'+name+i,o:jobs[i]})}else w.postMessage(null)}
  w.on('message',d=>{arr.push(d);next()})
  w.on('exit',resolve);w.on('error',reject);next()
 })))
 arr.sort((a,b)=>a.v-b.v)
 fs.writeFileSync('trials/'+name+'-rank.json',JSON.stringify(arr))
 console.log('elapsed',(Date.now()-start)/1000,'survived',arr.filter(r=>r.v<10000).length,'/',arr.length)
 console.log('id score',Object.keys(arr[0].sc).join(' '))
 for(let {v,id,sc} of arr.slice(0,12))console.log(id,v.toFixed(2),Object.values(sc).map(x=>x.toFixed(2)).join(' '))
}else parentPort.on('message',job=>{
 if(!job){parentPort.close();return}
 let {id,o}=job
 const sol=solve(o)
 fs.writeFileSync(id+'.json',JSON.stringify(sol))
 parentPort.postMessage({id,o,...score(sol)})
})
