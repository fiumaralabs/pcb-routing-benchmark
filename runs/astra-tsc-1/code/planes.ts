import {read,write,dist,pwr,isRF,layers,short} from './board'
import {resume} from './recover'
import {cost} from './refine'
import {stats,rect} from './geometry'
export function priority(src,c={}){
  const events=[...src.events]
  const list=src.traces.slice()
  const layer=c.layer??'inner2'
  const premium=c.exclusive??false
  let trials=0
  const order=list.map((t,i)=>({t,i,len:stats([t]).layers[layer]??0})).filter(({t,len})=>len>(c.min??0)&&!pwr(t.connection_name)&&t.connection_name!=='GND'&&(!c.nets||c.nets.includes(short(t.connection_name)))).sort((a,b)=>b.len-a.len)
  for(const {t,i,len} of order){
    const j=t.sourceJob
    if(list.some(q=>q.parameters.branch?.some(v=>t.route.some(p=>p.route_type==='via'&&dist(v,p)<.01))))continue
    if(t.parameters.branch&&t.parameters.branch[0].layer!=='top')continue
    const r=resume({...src,traces:list.filter((t,k)=>k!==i)},{fourth:c.fourth??1030})
    for(const a of r.d.components.filter(c=>['U1','L1'].includes(c.ref)).map(c=>c.court))
      r.ob.push(rect(a,a.w+.24,a.h+.24,['top'],'',{keepout:true}))
    const initial=cost(r,t)
    let best=null,solution,rank=Infinity
    const opts=[]
    const use=(layer==='inner2'?[-1,premium?-1:1340]:[premium?-1:1520,-1])
    const costs=[1230,-1,...use,-1,1000]
    const end=j.ids.some(id=>id.startsWith('J20.'))
    const orig={...t.parameters,costs,its:Math.max(26000,t.parameters.its??0)}
    if(end)delete orig.endLayer
    const relaxed={step:.025,width:.1,anchor:true,rfMargin:.01,tight:true,h:1.41,viaCost:16500,turnCost:2400,costs,its:44000,allowViaInPad:true}
    for(const a of [
       orig,{...relaxed,allowViaInPad:false,step:.05,h:1.22},
       relaxed,{...relaxed,flip:true,anchor:'start'},{...relaxed,step:.02,anchor:'start',h:1.5,its:70000},
       {...relaxed,step:.025,anchor:'start',clearance:.085},
       {...relaxed,flip:true,anchor:true,h:1.24,its:65000,clearance:.08},
       {...relaxed,flip:true,step:.02,clearance:.08,anchor:'start',h:1.6,its:65000},
       {...relaxed,flip:false,step:.0125,anchor:true,h:1.65,its:125000}
    ].slice(0,c.tries??9)){
      const opt={...a,maxVias:initial.vias+(c.extra??1),maxLength:initial.length+Math.min(3.75,initial.length*.3+.5)}
      const res=r.raw(j,opt)
      trials++
      if(!res)continue
      const cand={...res.t,...res.info,sourceJob:j,pcb_trace_id:t.pcb_trace_id}
      const q=cost(r,cand)
      if(q.layers[layer]||q.vip>initial.vip+(c.addVIP??0))continue
      const gain=q.score+.3*(q.layers.inner3??0)+.4*(q.layers.inner2??0)
      if(gain<rank){rank=gain;solution=cand;best=q}
      if(gain<initial.score+.25)break
    }
    const line=s=>[s.length.toFixed(2),s.vias,s.vip,Object.keys(s.layers).join()].join('/')
    console.log(i,short(j.name),line(initial),'->',best?line(best):'no replacement')
    if(best){
      list[i]=solution
      events[i]={time:Date.now(),job:j,trace:t.pcb_trace_id,solver:solution.solver}
    }
  }
  const r=resume({...src,traces:list,events})
  console.log(trials,'KRT calls',stats(r.traces).layers)
  return {...r.out(),regions:src.regions}
}
if(import.meta.main){
 const [src,dest,opt='{}']=process.argv.slice(2)
 write(dest+'.json',priority(read(src),JSON.parse(opt)))
}
