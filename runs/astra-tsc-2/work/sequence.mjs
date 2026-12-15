import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {verify,geometry} from './validate.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts} from './route.mjs'
import {localGroups,populate,reservations,probe} from './plan.mjs'
import fs from 'node:fs'

export function trialList(e,my,opts={}){
 const {a,b,d,net}=e
 const reverse=my.some(r=>r.id===b.id)
 const isVip=my.some(r=>r.vip)
 const direct=d<3.6
 const near=d<6.0
 const defaults=attempts(e,opts)
 const local=my.length>0&&my.some(p=>p.id.startsWith('U5'))
 const regular=local?.1:.127
 const step=opts.step??(direct?.025:local?.04:.05)
 const tight=opts.denseWidth??.1
 const cost=opts.viaCost??43000
 const maxIt=opts.maxIt??50000
 const hWeight=opts.hWeight??1.32
 const cfg={step,width:regular,turnCost:4100,viaCost:cost,clearance:.094,reverse,reach:near?1.7:2.5,hWeight,maxIterations:maxIt}
 let list=[]
 if(!my.length){
   list.push({...defaults[0],maxIterations:maxIt})
   if(e.net==='VIN')list.push({...defaults[1],maxIterations:maxIt})
 }
 if(my.length||!direct)list.push(cfg)
 if(!isVip||direct)list.push({...cfg,width:tight,step:near?.025:.04,turnCost:3000,viaCost:30000,protect:.14,clearance:.081,hWeight:hWeight+.1,reverse:!reverse})
 if(my.length&&!isVip)list.push({...cfg,width:tight,step:.025,turnCost:2500,viaCost:18500,hWeight:hWeight+.25,protect:.135,diag:.05,clearance:.076,reach:2,maxIterations:maxIt})
 list.push({...cfg,width:.1,step:.025,turnCost:2500,viaCost:18000,hWeight:1.55,protect:0,clearance:.079,diag:.055,reach:2})
 list.push({...cfg,width:.1,step:.02,turnCost:2600,viaCost:16500,hWeight:1.65,protect:0,clearance:.072,diag:.04,reach:2.35,maxIterations:maxIt,reverse:!reverse})
 return list
}
export function run(config={},placement=load('placement.json')){
 const start=Date.now(),job=buildJob(placement,config)
 const {early,rest}=localGroups(placement,config)
 populate(job,early)
 const {traces,objs,details,fail}=job
 const plans=reservations(job,rest,config)
 const working=new Map(plans.map(p=>[p.id,p]))
 for(const p of plans.filter(p=>power.includes(p.net))){
   if(!verify(p.t,objs,{viaEdge:0,signalLayers:['top','inner3']}).length){
    job.accept(p.t)
    working.delete(p.id)
   }
 }
 const remaining=rest.slice()
 let t0=Date.now()
 const makeProxies=()=>[...working.values()].flatMap(r=>r.copper)
 let routed=0
 for(const e of remaining){
  const pl=[...working.values()].filter(p=>p.net===e.net)
  const my=pl.filter(p=>p.id===e.a.id||p.id===e.b.id)
  const old=objs.length
  const reserved=makeProxies().filter(o=>o.net!==e.net)
  objs.push(...reserved)
  const generated=trialList(e,my,config)
  let best=job.route(e,generated)
  objs.splice(old,reserved.length)
  if(best){
   for(const p of my)working.delete(p.id)
   routed++
  }
  if(++job.processed%10===0||Date.now()-t0>4000){console.log('progress',routed,fail.length,'time',(Date.now()-start)/1000);t0=Date.now()}
 }
 job.powerTaps()
 console.log('routed',traces.length,'failed',fail.length,'time',((Date.now()-start)/1000).toFixed(2),'s',measures(traces))
 return {...placement,traces,details,fail,config}
}
if(process.argv[1]?.endsWith('/sequence.mjs')){
 const config=JSON.parse(process.argv[3]||'{}')
 const result=run(config,load(process.argv[4]||'placement.json'))
 save(process.argv[2]||'trials/auto.json',result)
}
