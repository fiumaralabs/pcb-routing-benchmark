import {read,write} from './board'
import {resume} from './recover'
import {jobPair} from './router'
import {stats} from './geometry'
export function trunk(src){
  // When the planes are re-solved don't assume the previous split persists.
  const prior=src.traces.filter(t=>!(t.sourceJob.type==='islands'&&t.connection_name==='VDD_HOST_1V8'))
  const r=resume({...src,traces:prior})
  r.events=prior.map((t,i)=>({...src.events.find(e=>e.trace===t.pcb_trace_id),trace:'c1_'+i}))
  const j=jobPair(r.pin('J20.7'),r.pin('C2.1'))
  for(let width of [.68,.60,.5,.44,.38]){
     let t=r.attempt(j,{width,top:true,anchor:'start',step:.025,maxLength:j.span*1.35,its:24000,turnCost:5500,h:1.04})
     if(t){ console.log('VIN entry',width,stats([t]).length);break }
  }
  return {...r.out(),regions:src.regions}
}
if(import.meta.main){
 const [src,dest]=process.argv.slice(2)
 write(dest+'.json',trunk(read(src)))
}
