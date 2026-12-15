import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {verify,geometry} from './validate.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts} from './route.mjs'
import fs from 'node:fs'

export function probe(a,objs,options={}){
 const layer=options.layer??'inner3'
 const e=tap(a,layer)
 const settings={width:.1,step:.025,clearance:.085,protect:.195,viaCost:5200,turnCost:1600,hWeight:1.45,reach:1.48,maxIterations:3800,layerCosts:layers.map(l=>l===layer||l===a.layers[0]?1000:1e6)}
 const trials=[
  {step:.025,clearance:.094,protect:.18},
  {step:.02,clearance:.082,protect:.14,diag:.04},
  {step:.0125,clearance:.077,protect:.10,diag:.04},
  {step:.025,clearance:.085,protect:0},
  {step:.02,clearance:.064,protect:0,diag:.04},
  {step:.0125,clearance:.055,protect:0,diag:.035}
 ]
 for(let opt of trials){
   if(options.noVip&&opt.protect<.10)break
   const cfg={...settings,...opt}
   const {t}=solveEdge(e,objs,cfg)
   if(!t)continue
   const issues=verify(t,objs,{viaEdge:opt.protect>0?.127:0,signalLayers:[a.layers[0],layer]})
   if(issues.length)continue
   const all=elements(t)
   const v=all.find(p=>p.kind==='via')
   if(!v)continue
   const copper=all.filter(p=>p.kind==='via'||p.layers.includes(a.layers[0]))
   return {id:a.id,net:a.net,copper,t,settings:cfg,v,dist:dist(a,v),vip:geometry(objs.find(o=>o.id===a.id),v)<.126}
 }
}
export function localGroups(pre,config={}){
 let N=nets(getPads(pre.prefix)),edges=goals(pre.prefix,config)
 let early=[],rest=[]
 for(let e of edges){
   if(e.net==='VDD_HOST_1V8'&&e.a.ref==='U5'&&e.b.ref==='U5'&&e.d>1.3)continue
   if(rf.has(e.net)||/HOST_X|HOST_DCC|RESERVED_LINK|U1_SW/.test(e.net)||(/HOST_DEC/.test(e.net)&&e.d<2.1)||power.includes(e.net)&&e.d<2.1||e.net.includes('MODEM_USB_D'))early.push(e)
   else rest.push(e)
 }
 const gr=N.GND.filter(p=>p.ref==='U5')
 for(const e of mst(gr))early.push({...e,id:routeId(e),net:'GND',priority:-50})
 return {early,rest}
}
export function populate(job,early){
 for(const e of early){
  let trials=attempts(e)
  if(e.net==='GND')trials=[{width:.18,step:.025,reach:1.1},{width:.127,step:.02,reach:1.1}]
  if(e.net.includes('MODEM_USB_D'))trials=[{width:.127,step:.04,turnCost:5000,onlyTop:true,viaCost:1e6,reach:2,maxIterations:50000},...trials]
  job.route(e,trials)
 }
}
export function reservations(job,rest,opts={}){
 const o=job.objs.slice(),pp=job.pads
 let potentials=pp.filter(p=>p.ref==='U5'&&!['GND'].includes(p.net)&&!rf.has(p.net)||p.ref==='Q1'&&p.net!=='GND')
 potentials=potentials.filter(p=>!job.traces.some(t=>t.link.includes(p.id))&&(power.includes(p.net)||rest.some(e=>e.a.id===p.id||e.b.id===p.id)))
 const plans=[]
 if(opts.order==='even')potentials.sort((a,b)=>a.number%2-b.number%2)
 if(opts.order==='odd')potentials.sort((a,b)=>b.number%2-a.number%2)
 if(opts.order==='reverse')potentials.reverse()
 for(const p of potentials){
  let res=probe(p,o)
  if(res){
   plans.push(res)
   o.push(...res.copper)
  }
  if(opts.verbose)console.log(point(p),p.net.split('/').pop(),res?[res.vip?'VIP':'OK',res.dist.toFixed(2),res.v.x,res.v.y].join(' '):'fail')
 }
 console.log('probe',potentials.length,plans.length,'via-in-pad',plans.filter(p=>p.vip).length,'missing',potentials.filter(p=>!plans.some(q=>q.id===p.id)).map(p=>p.id))
 return plans
}
if(process.argv[1]?.endsWith('/plan.mjs')){
 const config=JSON.parse(process.argv[2]||'{}')
 const pre=load('placement.json'),job=buildJob(pre),{early,rest}=localGroups(pre,config)
 populate(job,early)
 console.log('before',measures(job.traces))
 const plans=reservations(job,rest,config)
 save('trials/pre.json',{...pre,traces:job.traces,plans})
}
