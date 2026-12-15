import {Router,PL,jobPair,netPairs,defaultCosts,terminal} from './router'
import {read,write,isRF,pwr,dist,short,layers} from './board'
import {stats,point} from './geometry'
import {regionsForPour} from './pour'
import {supply,powerJobs,configs,fmt} from './solve'
const host=j=>j.ids.find(p=>p.startsWith('U5.'))
const hnum=j=>Number((host(j)??'').split('.')[1]?.split('#')[0])
const clock=j=>/HOST_X[CL]/.test(j.name)
const usb=j=>/MODEM_USB_D/.test(j.name)
const zero=-1
export const signalCosts=[1260,zero,1340,1100,zero,1000]
const topCost=[1000,zero,1360,1120,zero,1040]
export function makeJobs(r,c){
 const plan=r.all.concat(powerJobs(r))
 for(const pin of c.ground??[]){
    const p=r.pin(pin)
    if(p.net!=='GND')throw Error('ground')
    plan.push({name:'GND',type:'plane',ids:[p.id],span:0})
 }
 function order(j){
   const n=j.name
   const i=hnum(j)
   const supply=j.type==='plane'
   if(isRF(n))return -100
   if(clock(j))return -95
   if(n.endsWith('U1_SW'))return -93
   if(/HOST_DCC|HOST_DECD|GNSS_RESERVED/.test(n))return -91
   if(n.endsWith('HOST_RESET_IC')&&i)return -90
   if(usb(j))return -89
   if(supply){
     if(c.pins?.includes(j.ids[0].split('#')[0]))return -87.9
     if(n==='GND')return c.gprio??-87.7
     if(n==='VIN'||j.ids[0].startsWith('U1.'))return -88
     return i?(c.rail??-76):-20
   }
   if(c.modemN&&n.endsWith('/MODEM_nRESET'))return c.modemN
   if(c.key&&n.endsWith('/MODEM_POWERKEY'))return c.key
   if(c.hreset&&n.endsWith('/HOST_MODEM_RESET')&&j.ids.some(p=>p.startsWith('Q1')))return c.hreset
   if(c.modem&&/MODEM_nRESET|SIM1_CLK_RAW|\/MODEM_POWERKEY/.test(n))return c.modem
   if(/HOST_DECA/.test(n))return c.deca??-85
   if(i){
      if(c.early?.includes(i))return -87+c.early.indexOf(i)*.01
      if([13,14,23,24,25,26].includes(i))return -80
      const k=c.reverse?-1:1
      const w=c.weight??0
      return -60+((i+(c.odd??0))%2)*(c.prime??8)+k*((i%12)*.02)+(c.uorder?.[Math.floor((i-1)/12)]??0)-w*j.span
   }
   if(/MODEM_USB_VBUS|SIM2_DET/.test(n))return -35
   if(j.span<1.6)return -78
   return -25
 }
 for(const j of plan)j.priority=order(j)
 return plan.sort((a,b)=>a.priority-b.priority||a.span-b.span)
}
export function cfgs(j,c){
 const n=j.name,hi=hnum(j)
 const near=j.span<4
 const end=j.ids.some(p=>p.startsWith('J20.'))
 const flip=hi&&!j.ids[0].startsWith('U5.')
 const fine={width:.1,step:.025,anchor:true,rfMargin:.01,tight:true,h:1.55,viaCost:19500,turnCost:2200,its:48000}
 const via={...fine,allowViaInPad:hi?'host':true}
 if(isRF(n)||clock(j)||n.endsWith('U1_SW')||usb(j))return configs(j,c)
 const w=/HOST_DCC|HOST_DEC/.test(n)?.16:(c.width??.127)
 const opt={width:w,step:hi?.025:.05,anchor:true,viaCost:hi?30000:24000,turnCost:hi?3200:1850,rfMargin:.05,h:1.48,its:40000}
 const trials=[]
 if(near||/HOST_DCC|HOST_DEC|HOST_RESET_IC/.test(n)){
   trials.push({top:true,width:w,range:1.3,step:.025,maxLength:j.span*1.50+.28,its:9500,anchor:true,rfMargin:.05,h:1.2})
   if(hi)trials.push({top:true,width:.10,range:1.3,step:.0125,maxLength:j.span*1.6+.28,its:14000,anchor:true,rfMargin:0,h:1.4})
 }
 if(hi&&j.span>4&&(!c.long||c.long===1)){
   const canVip=(hi+(c.odd??0))%2===(c.viaParity??0)
   trials.push({...opt,width:c.hw??.115,step:.025,viaCost:c.vc??12000,turnCost:2200,h:c.hh??1.32,
      flip,tight:true,allowViaInPad:canVip&&!c.off?'host':false,costs:c.costs??signalCosts,endLayer:end?'bottom':undefined})
 }
 trials.push(opt)
 if(!hi)trials.push({...fine,width:c.width??.11})
 trials.push({...via,flip,costs:signalCosts})
 trials.push({...via,flip:!flip,step:.02,rfMargin:0,allowViaInPad:true,its:60000})
 if(c.more)trials.push({...via,step:.0125,rfMargin:0,h:1.65,allowViaInPad:true,its:145000,flip})
 return trials
}
export function plane(r,j,c){
 const p=r.d.index[j.ids[0]]
 if(p.net==='GND'){
   if(c.groundVia?.includes(p.id.split('#')[0])&&r.attempt(j,{width:.13,step:.025,anchor:'start',costs:[1000,1000,-1,-1,-1,-1],range:1.8,viaCost:5000,its:8500,maxLength:1.5,maxVias:1,allowViaInPad:true,tight:true}))return true
   if(r.fan(p,{width:.15,maxLength:1.6})||r.fan(p,{width:.1,maxLength:1.3,direction:'left'}))return true
   const costs=[1000,1000,-1,-1,-1,-1]
   if(r.attempt(j,{width:.13,step:.025,anchor:'start',costs,range:1.8,viaCost:5000,its:12000,maxLength:3.2,maxVias:1}))return true
   return false
 }
 if(supply(r,p))return true
 for(const step of [.025,.02]){
   let t=r.attempt(j,{width:.127,allowViaInPad:true,anchor:true,step,tight:true,its:7000,rfMargin:0,maxVias:1})
   if(t)return true
 }
 return false
}
export function batch(solution,c={}){
 const r=new Router(solution,c)
 const start=performance.now(),failed=[]
 const list=makeJobs(r,c)
 for(const j of list){
   if(c.hostOnly&&j.priority>-40)continue
   const t=performance.now()
   const trials=j.type==='plane'?[]:cfgs(j,c)
   if(c.strong&&host(j)&&!isRF(j.name)&&!clock(j)&&j.span>1.5){
      const flip=!!j.ids[1]?.startsWith('U5')
      const lead={width:c.hw??.10,anchor:true,rfMargin:.01,tight:true,h:c.hh??1.4,viaCost:c.vc??18000,turnCost:c.tc??2000,its:24000,allowViaInPad:true,flip,costs:c.costs??[1450,-1,1175,1075,-1,1000],step:.025}
      if(c.below&&j.span>5&&j.ids.some(p=>p.startsWith('J20.')))lead.endLayer='bottom'
      trials.splice(j.span<4?2:0,0,lead)
      if(c.tune)trials.push({...lead,open:true,step:.025,clearance:.085,tight:false},{...lead,h:1.75,flip:!flip,step:.025,open:true,rfMargin:0},{...lead,open:true,rfMargin:0,step:.025,clearance:.08})
   }
   if(c.modemN&&j.name.endsWith('/MODEM_nRESET'))trials.unshift({width:.1,step:.025,anchor:'start',h:1.38,viaCost:19000,turnCost:2000,tight:true,allowViaInPad:true,costs:[1450,-1,1175,1075,-1,1000]})
   const result=j.type==='plane'?plane(r,j,c):trials.some(cfg=>r.attempt(j,c.fast?{...cfg,its:Math.min(cfg.its??40000,c.fast)}:cfg))
   let str=result?'OK':'FAIL'
   if(!result&&j.name!=='GND')failed.push(j)
   const ms=performance.now()-t
   if(c.verbose||!result||ms>1000)console.log(str,r.traces.length,Math.round(ms),fmt(j),result?'':r.errors.at(-1)?.error?.slice(0,70))
 }
 const output={...r.out(),failed,regions:regionsForPour,elapsed:(performance.now()-start)/1000}
 console.log('elapsed',output.elapsed,'solved',r.traces.length,'failed',failed.length,'calls',r.counts,'stats',output.stats.vias,output.stats.length,output.stats.segments,output.stats.layers)
 return {output,r}
}
if(import.meta.main){
 const [src='cache/34.json',dest='tmp/run5',opts='{}']=process.argv.slice(2)
 const solution=read(src)
 const {output,r}=batch(solution,JSON.parse(opts))
 write(dest+'.json',output)
 write(dest+'-errors.json',r.errors)
}
