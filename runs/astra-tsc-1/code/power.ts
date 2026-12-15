// Alternate netlist decomposition: connect local bypass loops on top,
// then route each bank's feeds using the tscircuit plane fanout solvers.
import {read,write,layers,short} from './board'
import {stats} from './geometry'
import {Router,PL,jobPair} from './router'
import {resume} from './recover'
function name(id){return id.split('#')[0]}
export function localLoops(src){
  const supplyLinks=[
    ['U3.42','U3.43',.50],['U3.42','C5.1',.45],['U3.43','C6.1',.45],
    ['C4.1','C5.1',.44],['C4.1','C6.1',.44],['C7.1','C5.1',.44],['C1.1','C6.1',.44],
    ['C7.1','C2.1',.44],['C1.1','C3.1',.44],
    ['U1.4','C8.1',.35],['U1.6','C9.1',.32],['L1.2','C9.1',.50],
    ['U8.8','C43.1',.28],['U5.47','U5.48',.18],['U5.36','C33.1',.17],
    ['U10.J4','C81.1',.19],['U10.B1','C80.1',.19]
  ]
  const direct=['C4.1','C5.1','C6.1','C7.1','C1.1','U8.8','U5.48','U5.36','U10.B1','U10.J4']
  const feeds=['L1.2','C9.1','U1.4','U1.6']
  const cache=src.traces.filter(t=>!(t.sourceJob.type==='plane'&&direct.concat(feeds).includes(name(t.sourceJob.ids[0]))))
  const previous=new Map(src.traces.filter(t=>t.sourceJob.type==='plane').map(t=>[name(t.sourceJob.ids[0]),t]))
  const r=resume({...src,traces:cache})
  r.events=cache.map((t,i)=>({...src.events.find(e=>e.trace===t.pcb_trace_id),trace:'c1_'+i}))
  function fallback(s){
    const t=previous.get(s)
    r.retain(t,t.sourceJob,t)
  }
  for(const [a,b,width] of supplyLinks){
    const p=r.pin(a),q=r.pin(b)
    if(p.net!==q.net){console.log('unrelated pins',a,b);continue}
    const j=jobPair(p,q)
    const widths=[width,width*.85,width*.7].filter(w=>w>=.127)
    let done=false
    for(const w of widths)for(const rev of [false,true]){
      if(done)break
      const t=r.attempt(j,{width:+w.toFixed(3),step:.025,anchor:'start',top:true,flip:rev,h:1.04,turnCost:5100,its:39000,maxLength:j.span*1.50+.1})
      if(t){
        console.log('direct',a,b,w,stats([t]).length)
        done=true
      }
    }
    if(!done)console.log('No short top path',a,b)
  }
  for(const pin of direct){
    if(!r.used.has(r.pin(pin).id))fallback(pin)
  }
  for(const pin of feeds){
    const p=r.pin(pin)
    const big=pin==='L1.2'||pin==='C9.1'
    const j={name:p.net,type:'plane',ids:[p.id],span:0}
    let solved=false
    const costs=layers.map(l=>l==='top'||l===PL[p.net]?1000:-1)
    for(const width of (big?[.5,.4,.32]:[.32,.27,.22])){
      const viaDiameter=big?.4:.3,viaHoleDiameter=big?.2:.15
      const c={width,viaDiameter,viaHoleDiameter}
      if(r.fan(p,{...c,maxLength:1.5})||r.attempt(j,{...c,costs,step:.025,anchor:'start',maxVias:1,maxLength:3.1,range:2,its:9000})){solved=true;break}
    }
    if(!solved&&pin==='L1.2')solved=!!r.attempt(j,{width:.38,allowViaInPad:true,viaDiameter:.4,viaHoleDiameter:.2,step:.025,anchor:'start',costs,maxVias:1,range:1.65,its:10000})
    if(!solved)fallback(pin)
    const t=r.traces.at(-1)
    console.log('feed',pin,solved,t.route[0].width,stats([t]).length)
  }
  return {...r.out(),regions:src.regions}
}
if(import.meta.main){
 const [src,dest]=process.argv.slice(2)
 const pcb=localLoops(read(src))
 write(dest+'.json',pcb)
}
