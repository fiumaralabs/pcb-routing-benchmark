// Alternate routing orders for crowded groups. Each pass starts with the
// previously solved jobs outside the group, as fixed autorouter obstacles.
// Whole tscircuit solutions are reused or solved again, never spliced.
import {read,write,layers,short,isRF} from './board'
import {stats} from './geometry'
import {Router,PL,jobPair,terminal} from './router'
import {plane,cfgs} from './sequence'
import {bridge,resume,supplyGroups} from './recover'
import {regionsForPour} from './pour'
function id(x){return x.split('#')[0]}
function group(r,p){
  const pp=r.pin(p)
  const ids=new Set([pp.id])
  let via=[]
  for(let i=0;i<5;i++){
    for(const t of r.traces){
       if(!t.sourceJob.ids.some(s=>ids.has(s)))continue
       for(const s of t.sourceJob.ids)ids.add(s)
       if(i===4)for(const v of t.route)if(v.route_type==='via')via.push([v.x,v.y])
    }
  }
  return {ids:Array.from(ids),via}
}
function advanced(r,j,c){
   const hasHost=j.ids.some(s=>/^U5\./.test(s))
   const opt={width:c.w??.10,anchor:hasHost?true:'start',rfMargin:.01,tight:true,h:c.h??1.38,viaCost:c.vc??15000,turnCost:c.tc??2000,its:48000,allowViaInPad:c.vip??true,costs:c.costs??[1450,-1,1175,1075,-1,1000],step:.025,flip:!!c.flip}
   if(j.ids.some(p=>p.startsWith('J20.')))opt.endLayer='bottom'
   let alternatives=[
     opt,{...opt,flip:!opt.flip,anchor:'start'},{...opt,anchor:'end',step:.02},
     {...opt,step:.025,clearance:.08},{...opt,step:.02,flip:!opt.flip,clearance:.08},{...opt,step:.025,clearance:.075,anchor:'end'},
     {...opt,flip:!opt.flip,step:.0125,its:155000},
     {...opt,step:.0125,h:1.55,its:130000},
   ]
   if(c.grid)alternatives.unshift({...opt,...c.grid})
   if(c.standard)alternatives=[...cfgs(j,c),...alternatives]
   for(const a of alternatives.slice(0,c.tries??20))if(r.attempt(j,a))return true
   return false
}
function processJob(r,pins,c={}){
  const p=r.pin(pins[0]),n=p.net
  const planeJob={name:n,type:'plane',ids:[p.id],span:0}
  if(pins.length===1){
    const g=group(r,pins[0])
    if(c.fan&&r.fan(p,c.fan))return true
    if(c.grid&&r.attempt(planeJob,{costs:layers.map(l=>l==='top'||l===PL[n]?1000:-1),anchor:'start',step:.025,width:.13,maxVias:1,...c.grid}))return true
    if(plane(r,planeJob,c))return true
    if(c.skipBridge)return false
    const to=r.d.names[n].filter(a=>a!==p&&r.used.has(a.id))
    return supplyGroups(r,n,g,[{ids:to.map(a=>a.id),via:[]}],c)
  }
  const q=r.pin(pins[1]),j=jobPair(p,q)
  if(c.connection){
    if(bridge(r,n,group(r,pins[0]),group(r,pins[1]),c.connection))return true
    if(c.connection.only)return false
  }
  if(advanced(r,j,c))return true
  return c.last?bridge(r,n,group(r,pins[0]),group(r,pins[1]),c.last):false
}
export function rerun(src,c){
  const base=(c.jobs??[]).map(spec=>typeof spec==='string'?{pins:spec}:spec)
  const plan=base.map(row=>({...row,ids:row.pins.split(' ')}))
  const prior=src.traces.filter(t=>!plan.some(job=>job.ids.length===t.sourceJob.ids.length&&job.ids.every(s=>t.sourceJob.ids.some(q=>s===id(q)))))
  const r=resume({...src,traces:prior,events:prior.map(t=>src.events.find(e=>e.trace===t.pcb_trace_id))},{...c.router})
  r.events=prior.map((t,i)=>({...r.events[i],trace:'c1_'+i}))
  const missed=[]
  for(const z of plan){
     const t0=performance.now()
     const solved=processJob(r,z.ids,{...c.defaults,...z})
     if(!solved)missed.push(z.pins)
     let t=r.traces.at(-1),s=stats([t])
     if(!c.quiet)console.log(z.pins,solved?['OK',s.vias,s.length,t.route.filter(q=>q.route_type==='via').map(q=>[q.x,q.y].join()).join(' ')].join(' '):'FAIL '+r.errors.at(-1)?.error?.slice(0,62),Math.round(performance.now()-t0))
     if(!solved&&c.quit)break
  }
  return {r,output:{...r.out(),missed,regions:regionsForPour,sequence:c}}
}
if(import.meta.main){
 const [src,dest,opt]=process.argv.slice(2)
 const c=opt.startsWith('{')?JSON.parse(opt):read(opt)
 const {r,output}=rerun(read(src),c)
 write(dest+'.json',output)
 write(dest+'-errors.json',r.errors)
}
