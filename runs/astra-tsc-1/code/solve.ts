import {Router,PL,jobPair} from './router'
import {read,write,isRF,pwr,dist,short,layers} from './board'
import {stats} from './geometry'
import {regionsForPour} from './pour'
const simple=(j)=>short(j.name)
const id=(p)=>p.id.split('#')[0]
export const fmt=(j)=>short(j.name)+' '+j.ids.map(p=>p.split('#')[0]).join('-')
const isX=n=>/HOST_X[LC]/.test(n)
const isUSB=n=>n.includes('USB_D')
const sharp=n=>isRF(n)||isX(n)||n.endsWith('U1_SW')
const isHost=j=>j.ids.some(p=>p.startsWith('U5.'))
const priority=j=>isRF(j.name)?-30:isX(j.name)?-25:j.name.endsWith('U1_SW')?-22:
   /HOST_DCC|HOST_DECD|HOST_DECA|GNSS_RESERVED/.test(j.name)?-19:
   isUSB(j.name)?-16:j.span<2.8?-10:isHost(j)?-5:0
export function configs(j,c){
 const n=j.name
 if(isRF(n))return [{step:.0125,top:true,h:1.04,turnCost:9500},{step:.01,top:true,flip:true},{step:.00625,top:true}]
 let w=n.endsWith('U1_SW')?.32:/HOST_DC|HOST_DE/.test(n)?.16:isUSB(n)?.15:.127
 if(sharp(n))return [{top:true,width:w,step:.025},{top:true,width:w,step:.0125,flip:true},{top:true,width:.11,step:.0125}]
 if(isUSB(n))return [{width:.15,step:.05,endLayer:'bottom',costs:[1300,-1,-1,-1,-1,1000],h:1.1},{width:.127,step:.025,endLayer:'bottom'}]
 const opt={width:w,step:c.grid??.05,viaCost:c.viaCost??32000,h:c.h??1.32}
 const trials=[]
 if(j.span<4)trials.push({width:w,top:true,range:1,step:.025,maxLength:j.span*1.65+.35,its:5000})
 trials.push(opt,{...opt,step:.025,width:Math.min(w,.127),viaCost:50000,its:120000},{width:.1,step:.025,flip:true,range:5,its:160000})
 return trials
}
export function powerJobs(router){
 const jobs=[]
 for(const n of ['VIN','VDD_HOST_1V8']){
   const ps=router.d.names[n].filter(p=>!p.drill)
   for(const p of ps)jobs.push({name:n,type:'plane',ids:[p.id],span:0})
 }
 return jobs
}
export function supply(r,p,c={}){
 const n=p.net,ic=/^U/.test(p.ref)
 const big=n==='VIN'&&p.ref!=='U1'||p.ref==='L1'
 const w=big?.38:p.ref==='U5'?.16:ic?.21:p.ref.startsWith('R')?.127:.21
 const opt=big?{viaDiameter:.4,viaHoleDiameter:.2}:{}
 const cfg={width:w,...opt,...c}
 for(const opts of [cfg,{...cfg,direction:'left'},{width:Math.min(w,.16),clearance:.126}])if(r.fan(p,opts))return true
 const j={name:n,type:'plane',ids:[p.id],span:0}
 const costs=[1000,-1,-1,-1,-1,-1]
 costs[layers.indexOf(PL[n])]=1000
 for(const step of [.05,.025]){
   if(r.attempt(j,{width:step===.05?w:.127,step,range:1.8,costs,maxVias:1,viaCost:15000,its:16000}))return true
 }
 return false
}
export function solve(solution,c={}){
 const r=new Router(solution,c)
 const start=performance.now()
 const failed=[]
 const list=r.all.concat(powerJobs(r))
 function order(j){
   if(j.type==='plane'){
    if(j.name==='VIN'||j.ids[0].startsWith('U1.'))return -21
    if(j.ids[0].startsWith('U5.'))return -12
    return -2
   }
   return priority(j)
 }
 const plans=list.sort((a,b)=>order(a)-order(b)||a.span-b.span)
 for(const j of plans){
   const t=performance.now()
   const result=j.type==='plane'?supply(r,r.d.index[j.ids[0]]):configs(j,c).some(cfg=>r.attempt(j,cfg))
   let str=result?'OK':'FAIL'
   if(!result)failed.push(j)
   const ms=performance.now()-t
   if(c.verbose||!result||ms>800)console.log(str,r.traces.length,Math.round(ms),fmt(j))
 }
 const output={...r.out(),failed,regions:regionsForPour,elapsed:(performance.now()-start)/1000}
 console.log('elapsed',output.elapsed,'solved',r.traces.length,'failed',failed.length,'calls',r.counts,'stats',output.stats.vias,output.stats.length,output.stats.segments,output.stats.layers)
 return {output,r}
}
if(import.meta.main){
 const [src='cache/34.json',dest='tmp/run1',opts='{}']=process.argv.slice(2)
 const solution=read(src)
 const {output,r}=solve(solution,JSON.parse(opts))
 write(dest+'.json',output)
 write(dest+'-errors.json',r.errors)
}
