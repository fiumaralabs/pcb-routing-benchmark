// Sweep KRT cost functions, grid pitch, drill restrictions and layer choices.
// Evaluate complete alternatives for each two-terminal subproblem. Cached
// neighbours are passed to KRT unchanged on every independent solve.
import {read,write,dist,isRF,pwr,short,layers} from './board'
import {stats,rect,point} from './geometry'
import {ptBox} from './clearance'
import {resume} from './recover'
import {terminal} from './router'
import {fmt} from './solve'
export function cost(r,t,c={}){
  const s=stats([t])
  let vip=0,touch=0,via=0,narrow=0,prev
  for(const p of t.route){
    if(p.route_type==='via'){
       const d=Math.min(...r.d.names[t.connection_name].map(v=>ptBox(p,v.bb)))
       if(d<(t.viaHoleDiameter??.15)/2+.05)vip++
       if(d<(t.viaDiameter??.30)/2+.04)touch++
       prev=null
    }else{
       if(prev)narrow+=dist(prev,p)*Math.max(0,.127-p.width)
       prev=p
    }
  }
  let score=s.length+(c.bend??.093)*s.segments+(c.hole??2.65)*s.vias+
     (c.pad??2.7)*vip+.4*touch+(c.thin??2.3)*narrow+
     (c.planes??.115)*((s.layers.inner2??0)+(s.layers.inner3??0))+.06*(s.layers.inner4??0)
  return {...s,score,vip,touch}
}
function trials(j,s,c){
  const opts=[]
  const costs=[1000,-1,1340,1300,-1,1010]
  const normal={step:.025,width:.127,anchor:'start',h:1.16,viaCost:42000,turnCost:4100,rfMargin:.12,its:c.its??24000,open:true,costs}
  const opt={...normal,width:.1,tight:true,viaCost:27000,turnCost:3000,h:1.24,rfMargin:.035}
  const host=j.ids.some(p=>p.startsWith('U5.'))
  const end=j.ids.some(p=>p.startsWith('J20.'))
  if(s.vias===0||j.span<6){
     opts.push({...normal,top:true,its:8500},{...opt,flip:true,anchor:host?true:'start',top:true,its:9000})
     if(!s.vias)return opts
  }
  if(end){
    normal.endLayer='bottom'
    opt.endLayer='bottom'
  }
  const main={...normal,step:.05,h:1.16,viaCost:23000,turnCost:1950}
  const narrow={...opt,anchor:host?true:'start',step:.025,flip:!j.ids[0].startsWith('U5.'),h:1.43}
  opts.push(main,normal,narrow,{...opt,flip:true,anchor:'start'})
  if(!c.quick&&s.vip)opts.push({...narrow,flip:!narrow.flip,clearance:.085,tight:false},{...opt,step:.02,turnCost:2300,h:1.3,clearance:.09,its:34000})
  if(host&&s.vip&&!c.quick)opts.push({...normal,width:.11,allowViaInPad:'host',anchor:true,h:1.38})
  if(s.vip||s.vias>1||s.length>1.3*j.span){
    opts.push({...main,allowViaInPad:true},{...narrow,allowViaInPad:true},
              {...opt,allowViaInPad:true,flip:true,anchor:host?true:'start',h:1.48})
  }
  if(s.vias>=3)opts.push({...narrow,allowViaInPad:true,viaCost:42000,costs:[1050,-1,1050,1030,-1,1000],endLayer:undefined,h:1.11,step:.025,its:50000})
  return opts
}
function reserveSwitch(r){
 for(const a of r.d.components.filter(c=>['U1','L1'].includes(c.ref)).map(c=>c.court))
   r.ob.push(rect(a,a.w+.24,a.h+.24,['top'],'',{keepout:true}))
}
function altBranches(r,j,c){
   const opts=[]
   for(const i of [0,1]){
      const other=r.d.index[j.ids[1-i]]
      for(const t of r.traces){
         if(t.connection_name!==j.name||!t.sourceJob.ids.includes(j.ids[i]))continue
         for(const v of t.route.filter(q=>q.route_type==='via')){
           if(dist(other,v)>j.span+1.15)continue
           for(const l of ['bottom','inner4','inner2','inner3','top']){
             const branch=[point(v,l),terminal(other,{layer:other.drill?l:'top'})]
             const cfg={step:.025,width:.1,h:1.42,anchor:'start',branch,turnCost:2600,viaCost:24000,its:16000,rfMargin:.05,tight:true}
             opts.push(cfg,{...cfg,allowViaInPad:true})
           }
         }
      }
   }
   return opts
}
export function tune(src,c={}){
  let base=resume(src)
  const list=src.traces.slice()
  const order=list.map((t,i)=>{
     const s=cost(base,t,c)
     return {i,t,s,excess:s.score-t.sourceJob.span}
  }).filter(({t,s,excess})=>{
     const n=t.connection_name
     if(n==='GND'||pwr(n)||isRF(n)||/HOST_X|U1_SW|HOST_DC|MODEM_USB_D/.test(n))return false
     if(c.nets&&!c.nets.includes(short(n)))return false
     if(src.traces.some(q=>q.parameters.branch?.some(v=>t.route.some(p=>p.route_type==='via'&&dist(v,p)<.01))))return false
     return excess>(c.excess??1.8)
  }).sort((a,b)=>b.excess-a.excess)
  const runs=[]
  const events=src.events.slice()
  for(const {i,t,s} of order){
    const j=t.sourceJob
    let best=s,candidate=null
    const r=resume({...src,traces:list.filter((q,k)=>k!==i)},{fourth:c.fourth??1230,obstacleStep:.075})
    reserveSwitch(r)
    const mode=trials(j,s,c)
    if(c.branch)mode.push(...altBranches(r,j,c))
    for(const cfg of mode){
       const g=r.raw(j,{...cfg,maxLength:s.length+(s.vias?1.35:0),maxVias:s.vias})
       if(!g)continue
       const tr={...g.t,...g.info,sourceJob:j,pcb_trace_id:t.pcb_trace_id}
       const m=cost(r,tr,c)
       if(m.score+.005<best.score&&m.vip<=s.vip&&m.vias<=s.vias){
           best=m;candidate=tr
       }
    }
    const change=!!candidate
    runs.push({job:j,before:s,after:best,change,trials:r.counts.krt})
    if(change){
       list[i]=candidate
       events[i]={time:Date.now(),job:j,trace:t.pcb_trace_id,solver:candidate.solver}
       const line=s=>[s.length.toFixed(2),s.vias,s.vip,s.segments].join('/')
       console.log(i,fmt(j),line(s),line(best))
    }
  }
  const rr=resume({...src,traces:list,events})
  console.log('Improved',runs.filter(a=>a.change).length,'of',runs.length,'vias',src.stats.vias,'to',rr.out().stats.vias,'mm',src.stats.length,'to',rr.out().stats.length)
  return {output:{...rr.out(),regions:src.regions},runs}
}
if(import.meta.main){
 const [src,dest,opt='{}']=process.argv.slice(2)
 const {output,runs}=tune(read(src),JSON.parse(opt))
 write(dest+'.json',output)
 write(dest+'-tuning.json',runs)
}
