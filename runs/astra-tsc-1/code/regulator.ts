import {read,write,short,dist} from './board'
import {resume} from './recover'
import {jobPair} from './router'
import {stats,rect} from './geometry'
import {localLoops} from './power'
export function rails(src,c={}){
  const bypass=/SIM2_(CLK_RAW|RST_RAW|IO_RAW|DET|VOUT)|MODEM_USB_VBUS|FLASH_RESET/
  const keep=src.traces.filter(t=>!bypass.test(t.connection_name))
  const jobs=src.traces.filter(t=>bypass.test(t.connection_name)).map(t=>t.sourceJob)
  const base=localLoops({...src,traces:keep})
  const r=resume(base,{fourth:c.fourth??1190})
  const around=r.d.components.filter(c=>['U1','L1'].includes(c.ref)).map(c=>c.court)
  for(const a of around)r.ob.push(rect(a,a.w+(c.margin??.12)*2,a.h+(c.margin??.12)*2,['top'],'',{keepout:true}))
  const missed=[]
  const costs=[1150,-1,1620,1700,-1,1000]
  for(const j of jobs.sort((a,b)=>a.span-b.span)){
     let off=j.ids.some(s=>s.startsWith('J20.'))
     const w=j.name.endsWith('VOUT')?.17:.127
     const cfg={step:.025,width:w,anchor:'start',h:1.13,rfMargin:.16,viaCost:23500,turnCost:3500,costs,its:50000}
     const options=[
       {...cfg,top:true,maxLength:(1.25*j.span+.4),its:11000},
       {...cfg,endLayer:off?'bottom':undefined},
       {...cfg,step:.05,h:1.3,flip:true},
       {...cfg,width:.11,tight:true,h:1.4,rfMargin:.06},
       {...cfg,width:.1,tight:true,h:1.33,step:.02,flip:true},
       {...cfg,width:.1,tight:true,h:1.38,allowViaInPad:true},
     ]
     let t
     for(const o of options)if(t=r.attempt(j,o))break
     if(!t)missed.push(j)
     console.log(short(j.name),t?stats([t]).length:'FAIL',t?stats([t]).vias:'')
  }
  return {...r.out(),missed,regions:base.regions}
}
if(import.meta.main){
 const [src,dest,opt='{}']=process.argv.slice(2)
 write(dest+'.json',rails(read(src),JSON.parse(opt)))
}
