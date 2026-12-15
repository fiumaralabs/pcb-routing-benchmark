import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts} from './route.mjs'
import {localGroups,populate,reservations,probe} from './plan.mjs'
import {verify,geometry} from './validate.mjs'
import {escape,paired,reach,info} from './breakout.mjs'
export function dense(a,o,opt={}){
 const layer=opt.layer??'inner3'
 const e=tap(a,layer)
 const base={width:.1,step:.025,clearance:.085,protect:.14,viaCost:6100,turnCost:2800,hWeight:1.55,reach:1.45,maxIterations:4900,layerCosts:layers.map(l=>l===layer||l===a.layers[0]?1000:1e6),diag:.035}
 for(let mods of [...(opt.tests??[]),{protect:.16},{protect:.135,step:.02,clearance:.083,roundMask:true},{protect:.115,step:.0125,clearance:.078,roundMask:true},{protect:.13,step:.025,clearance:.064,roundMask:true},{protect:.15,step:.0125,clearance:.07,roundMask:true,margin:-.014},...(opt.vip?[{protect:0},{protect:0,step:.02,clearance:.068},{protect:0,step:.0125,clearance:.069,roundMask:true}]:[])]){
  const cfg={...base,...mods}
  const {t,error}=solveEdge(e,o,cfg)
  if(!t){if(opt.log)console.log('no',a.id,cfg.protect);continue}
  let all=elements(t),v=all.find(p=>p.kind==='via')
  let issues=verify(t,o,{viaEdge:cfg.protect===0?0:opt.minEdge??.126,signalLayers:[a.layers[0],layer]})
  if(opt.log)console.log(point(a),cfg.protect,v?.x,v?.y,issues[0]??'ok')
  if(issues.length||!v||all.filter(q=>q.kind==='via').length>1)continue
  const copper=all.filter(p=>p.kind==='via'||p.layers.includes(a.layers[0]))
  return {id:a.id,net:a.net,copper,t,settings:cfg,v,dist:dist(a,v),vip:geometry(o.find(e=>e.id===a.id),v)<.126}
 }
}
export function bankPlan(p,opts={}){
 let job=buildJob(p),{early,rest}=localGroups(p)
 const deferred=early.filter(e=>/HOST_XL2/.test(e.net))
 populate(job,early.filter(e=>!deferred.includes(e)&&!e.net.includes('USB_D')))
 const o=job.objs
 let u5=job.pads.filter(a=>a.ref==='U5'&&a.net!=='GND'&&!rf.has(a.net)&&!job.traces.some(t=>t.link.includes(a.id))&&!deferred.some(e=>e.a.id===a.id||e.b.id===a.id))
 const banks=[0,1,2,3].map(i=>u5.filter(p=>Math.ceil(+p.number/12)===i+1))
 let current=[]
 for(let [i,bank] of banks.entries()){
  let sort=opts.order?.[i]??0
  if(sort&1)bank.reverse()
  if(sort&2)bank.sort((a,b)=>(a.number%2-b.number%2)*(sort&4?-1:1))
  let idx=0
  for(let a of bank){
   const far=(a.number%2)===(opts.stag?.[i]??1)
   const guard=far&&i===3&&opts.left?opts.left:far?opts.long??.32:opts.short??.135
   const trials=[{step:.02,protect:guard,clearance:.082,roundMask:true},{step:.0125,protect:guard,clearance:.077,roundMask:true}]
   let r=i===3&&opts.legacy?probe(a,o):dense(a,o,{tests:trials,log:opts.pin===point(a),vip:true})
   if(r){
    current.push(r)
    o.push(...r.copper)
   }
   if(opts.verbose)console.log(point(a),r?[r.v.x,r.v.y,r.vip?'VIP':'OK'].join(' '):'fail')
   if(a.number==='3')populate(job,deferred)
   idx++
  }
 }
 console.log('plan',current.length,'VIPs',current.filter(r=>r.vip).map(r=>r.id.split(':')[0]).join(' '),'crystal',job.traces.filter(t=>t.connection_name.includes('HOST_XL2')).map(t=>measures([t])))
 return {job,current}
}
if(process.argv[1]?.endsWith('/density.mjs')){
 const file=load(process.argv[2]||'trials/space0.22-0.45.json')
 for(let arg of process.argv.slice(3))bankPlan(file,JSON.parse(arg))
}
