import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts,planeAttempts} from './route.mjs'
import {localGroups,populate,reservations,probe} from './plan.mjs'
import {verify,geometry} from './validate.mjs'
import {escape,paired,reach,info,clusters,paths,asPort} from './breakout.mjs'
import {bankPlan,dense} from './density.mjs'
import {connectPlane,localLink} from './planes.mjs'
import {usb} from './bus.mjs'
import {objects} from './close.mjs'

export function padAlias(a){
 return a.ref==='U5'&&a.number==='49'?'thermal':point(a)
}
export function supply(a,o,options={}){
 let layer=tap(a).plane
 let p=options.preplan??dense(a,o,{layer,tests:[{width:options.width??.16,step:.025,protect:.195},{step:.025,protect:.14,turnCost:560,roundMask:true}],vip:options.vip})
 let t
 if(p)t=connectPlane(a,o,{preplan:p,width:options.width})?.t
 if(!t){
  let e=tap(a)
  let tests=planeAttempts(e).map(s=>({...s,signalLayers:[a.layers[0],layer],maxIterations:9200,roundMask:true}))
  t=reach(e,o,tests)
 }
 if(!t||measures([t]).nv!==1)return
 return t
}
export function start(p,opts={}){
 const preliminary=bankPlan(p,{legacy:true,order:[0,0,1,1],...opts})
 const job=buildJob(p,{verbose:false})
 job.placement=p
 for(const t of preliminary.job.traces)job.accept(t)
 const plans=new Map(preliminary.current.map(r=>[r.id,r]))
 const pp=job.pads
 function obj(a){
  const reserved=[...plans.values()].filter(r=>r.id!==a?.id).flatMap(r=>r.copper)
  return job.objs.concat(reserved)
 }
 const lookup=id=>pp.find(p=>point(p)===id)
 function commit(t){
  if(t)job.accept(t)
  return t
 }
 function fromPad(a,res,options={}){
  const o=obj(a)
  let t
  if(power.includes(a.net)||a.net==='GND')t=supply(a,o,{...options,preplan:res})
  else t=escape(a,o,{preplan:res})?.t
  if(t){
    if(verify(t,job.objs,{viaEdge:.125,signalLayers:layers}).length)throw Error('Noncompliant fanout '+a.id)
    commit(t)
    plans.delete(a.id)
  }else if(!options.quiet)console.log('no access',point(a))
  return t
 }
 // Establish the heavily constrained package exits first, including each supply.
 const loop=pp.filter(p=>plans.has(p.id)&&!opts.omit?.includes(point(p)))
 const localOnly=opts.direct??[12,13,14,23,24,25,26,37]
 let direct=loop.filter(a=>a.ref==='U5'&&localOnly.includes(+a.number))
 for(let a of loop.filter(a=>!direct.includes(a))){
   let res=plans.get(a.id)
   fromPad(a,res,{width:a.net==='VDD_HOST_1V8'?.16:undefined})
 }
 for(let a of direct){
   let b=pp.find(b=>b.net===a.net&&b.id!==a.id)
   const e=paired(a,b)
   const tests=attempts(e).slice(0,3).map(s=>({...s,onlyTop:true,viaCost:1e6,maxIterations:12000}))
   const t=e.d<8&&reach(e,obj(a),tests)
   if(t){commit(t);plans.delete(a.id)}
   else fromPad(a,plans.get(a.id))
 }
 for(let [id,r] of [...plans.entries()])fromPad(pp.find(p=>p.id===id),r)
 console.log('host exits',plans.size,'missing',[...plans.keys()])
 const bus=usb(job,{layers:['bottom'],tests:[{step:.025,width:.199,clearance:.15,hWeight:1.04,turnCost:2800}]})
 if(!bus)console.log('no USB bus')
 else console.log('bus',bus.lengths)
 let {rest}=localGroups(p,opts)
 for(let e of rest.filter(e=>e.net==='VIN'))job.route(e)
 for(const id of (opts.add??['U10.H1','U10.G1','U10.G7','U10.F9'])){
  const a=lookup(id)
  let res=dense(a,obj(a))
  fromPad(a,res)
 }
 for(let n of power){
   const groups=clusters(pp,job.traces,n)
   for(let gr of groups){
    if(n==='VIN'||gr.some(p=>isEdge(p)||p.fromVia))continue
    let sorted=gr.slice().sort((a,b)=>b.w*b.h-a.w*a.h)
    let t
    for(const a of sorted)if(t=fromPad(a,null,{width:.20,quiet:true}))break
    if(!t)console.log('no supply',gr.map(point))
   }
 }
 const rails=opts.rails??['U3.42','U3.43','C4.1','U1.4','C8.1']
 for(let id of rails)fromPad(lookup(id),null,{width:.27})
 let gnd=opts.ground??'U5.32 U5.44 U1.1 U1.3 C8.2 C9.2 C4.2 C1.2 C2.2 C3.2 C40.2 C41.2 C42.2 C39.2 Y1.2 Y1.4 C35.2 C36.2 C37.2 C31.2 C32.2 C33.2 C34.2 C30.2 C43.2 C22.2 C80.2 C81.2 U10.F1 U10.A8 U8.4 C44.2 Q1.1 C26.2 U3.26 U3.34 U3.97'
 let no=[],gg=[]
 for(let id of gnd.split(' ').filter(Boolean)){
  let a=lookup(id)
  let near=gg.filter(g=>dist(g,a)<(opts.gap??1.32))
  if(near.length&&a.ref!=='U5'&&a.ref!=='U1'&&a.ref!=='Y1'){
    let t=localLink(a,near,obj(a),1.6,{maxCandidates:1})
    if(t){commit(t);continue}
  }
  let t=fromPad(a,null,{width:a.w<.4?.14:.20,quiet:true})
  if(t)gg.push(asPort(elements(t).find(x=>x.kind==='via'),a.net))
  else no.push(id)
 }
 console.log('ground without tap',no)
 let seed={...p,traces:job.traces,plans:[...plans.values()],groundMiss:no}
 info(seed)
 return seed
}
if(process.argv[1]?.endsWith('/setup.mjs')){
 const file=load(process.argv[2]||'trials/bplan.json')
 const result=start(file,JSON.parse(process.argv[4]||'{}'))
 save(process.argv[3]||'trials/seed.json',result)
}
