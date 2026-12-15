import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {verify} from './validate.mjs'
import {parts,getPads,rectOf,dist,mst,nets,rf,power,round,board} from './board.mjs'
import fs from 'node:fs'

export function goals(prefix,config={}){
 const pads=getPads(prefix),N=nets(pads),edges=[]
 for(let [net,pp] of Object.entries(N)){
  if(net==='GND'||pp.length<2)continue
  let tree=mst(pp)
  for(const edge of tree){
   if(net==='VDD_HOST_1V8'&&edge.d>(config.localV??2.3))continue
   if(net==='VIN'&&edge.d>5.2)continue
   let {a,b,d}=edge
   const ref=[a.ref,b.ref],id=routeId(edge),host=ref.includes('U5'),q=ref.includes('Q1')
   let priority=d
   if(rf.has(net))priority=-140+d
   else if(/U1_SW|HOST_DCC|HOST_X|RESERVED_LINK/.test(net))priority=-120+d
   else if(/HOST_DEC/.test(net))priority=-89+d
   else if(power.includes(net))priority=-80+d
   else if(/MODEM_USB_D/.test(net))priority=-68
   else if(/HOST_RESET_IC/.test(net))priority=-66+d
   else if(d<2.1)priority=-60+d
   else if(host)priority=-55+d
   else if(q)priority=-30+d
   if(isEdge(a)||isEdge(b))priority+=net==='VIN'||net.includes('USB_D')?0:3
   const boost=config.boost?.[id]??config.boost?.[net]
   if(boost!==undefined)priority=boost
   edges.push({...edge,id,net,priority})
  }
 }
 return edges.sort((a,b)=>a.priority-b.priority)
}
const signalLayers=['top','inner2','bottom']
const pwrPlane={VIN:'inner2',VDD_HOST_1V8:'inner3',GND:'inner1'}
const key=p=>p.ref?point(p):p.layer
export function attempts(e,cfg={}){
 const {a,b,d,net}=e
 const top=rf.has(net)
 const contains=ref=>a.ref===ref||b.ref===ref
 const vias=cfg.viaCost??52000,turnCost=cfg.turnCost??6400
 const base={viaCost:vias,turnCost,hWeight:cfg.hWeight??1.20,protect:cfg.protect??.195}
 if(top)return [.025,.02,.0125,.01].map((step,i)=>({step,width:.199,viaCost:1000000,onlyTop:true,turnCost:6500,reach:1.55,hWeight:1.025,reverse:i===2}))
 if(e.plane)return planeAttempts(e,cfg)
 if(/HOST_X/.test(net))return [.025,.02,.025,.02,.02].map((step,i)=>({step,width:i>1?.1:.127,reverse:i%2===1,reach:1.3,turnCost:6900,viaCost:i===4?80000:1000000,onlyTop:i!==4,hWeight:1.05}))
 const powerNet=power.includes(net)
 const thick=powerNet||/HOST_DCC|HOST_DEC|U1_SW|MODEM_IO_1V8|_VOUT|VBUS/.test(net)
 const small=contains('U10')||contains('U5')||contains('Q1')
 const vIn=net==='VIN'
 let width=net.includes('U1_SW')?.30:net.includes('HOST_DCC')?.18:thick?small?.162:vIn?.5:powerNet?.3:.18:.127
 if(contains('U1')&&powerNet)width=.26
 const med=width>.3?.3:width>.19?.19:width>.13?.13:.115
 const direct=e.d<2.2
 const defStep=direct?.025:cfg.step??.04
 const reverse=isEdge(a)||b.ref==='U5'
 const cost=thick?85000:vias
 const options=[
  {...base,step:defStep,width,viaCost:cost,reverse,reach:direct?1.12:2.4},
  {...base,step:direct?.02:.035,width:med,viaCost:cost*.8,reverse:!reverse,reach:direct?1.42:2.6,turnCost:4100},
  {...base,step:.025,width:thick?.127:.1,viaCost:30000,reverse,reach:direct?1.8:2.3,turnCost:3400,hWeight:1.32,protect:.155,diag:.045},
  {...base,step:.025,width:.1,viaCost:24000,reverse:!reverse,clearance:.092,turnCost:2600,protect:.13,diag:.04,reach:2.4,hWeight:1.5},
 ]
 return options
}
export function planeAttempts(e,cfg={}){
 const isVIN=e.net==='VIN',g=e.net==='GND'
 const lc=[1000,1e6,1e6,1e6,1e6,1e6]
 lc[['top','inner1','inner2','inner3','inner4','bottom'].indexOf(e.b.layer)]=1000
 if(e.a.layers.includes('bottom'))lc[5]=1000
 const pw=e.a.ref==='U5'||e.a.ref==='U10'||e.a.ref==='Q1'
 const options=[{width:pw?.16:isVIN?.38:.23,step:.03,protect:.20},{width:.127,step:.025,protect:.16},{width:.10,step:.02,protect:.126}]
 return options.map(s=>({...s,viaCost:18000,reach:1.8,turnCost:4200,layerCosts:lc,maxIterations:30000,viaMask:e.b.layer==='inner4'?'inner1':'inner4'}))
}
export function tap(a,layer=pwrPlane[a.net]){
 const b={x:a.x,y:a.y,net:a.net,layer}
 return {a,b,net:a.net,plane:layer,id:routeId({a,b}),d:0}
}
export function buildJob(placement,config={}){
 const objs=padObs(placement.prefix),traces=[],fail=[],details=[]
 const pads=getPads(placement.prefix),N=nets(pads)
 function accept(t){
  objs.push(...elements(t))
  traces.push(t)
 }
 function route(e,trials=attempts(e,config),required=true){
  const bad=[],start=Date.now(),id=e.id
  let best
  for(let [i,settings] of trials.entries()){
   const {t,error}=solveEdge(e,objs,settings)
   if(!t){bad.push({error});continue}
   const errors=verify(t,objs,{viaEdge:Math.min(.15,settings.protect??.18),signalLayers:e.plane?[...signalLayers,e.plane]:signalLayers})
   if(errors.length){bad.push({errors:errors.slice(0,4)});continue}
   const m=measures([t])
   const v=m.len+1.6*m.nv+.08*m.turn
   if(!best||v<best.v)best={v,m,t}
   if(!e.plane&&(m.nv>=3||m.len>e.d*1.6+1)&&i<1)continue
   if(e.plane&&m.len>3.0&&i<2)continue
   break
  }
  let elapsed=Date.now()-start
  if(best&&e.plane&&(best.m.nv!==1||best.m.len>6.0)){bad.push({error:'Plane escape exceeded budget',...best.m});best=null}
  if(best)accept(best.t)
  else if(required)fail.push({id,net:e.net,reason:bad})
  if(!best||config.verbose)console.log(best?traces.length:required?'FAIL':'skip',id,e.net,elapsed,best?[best.m.len.toFixed(2),best.m.nv,best.m.seg,best.t.route[0].width].join('/'):JSON.stringify(bad.map(x=>x.errors?.[0]??x.error?.slice(0,14))))
  details.push({id,elapsed,retries:bad.length,ok:!!best})
  return best
 }
 function powerTaps(){
  for(let net of power){
   const pp=N[net]
   let groups=pp.map(a=>[a])
   for(const t of traces.filter(t=>t.connection_name===net)){
    const [ia,ib]=t.link.split(' ~ ')
    const a=groups.find(g=>g.some(p=>p.id===ia)),b=groups.find(g=>g.some(p=>p.id===ib))
    if(a&&b&&b!==a){a.push(...b);groups.splice(groups.indexOf(b),1)}
   }
   for(let group of groups){
    const powered=group.some(p=>isEdge(p))||traces.some(t=>t.connection_name===net&&group.some(p=>t.link.includes(p.id))&&t.route.some(p=>p.route_type==='via'))
    const taps=[]
    let ranked=group.filter(p=>!isEdge(p)).sort((a,b)=>b.sx*b.sy-a.sx*a.sy)
    for(let p of ranked){
     if(powered||taps.length)break
     if(route(tap(p),undefined,false))taps.push(p)
    }
    if(!powered&&!taps.length)fail.push({net,id:group.map(p=>p.id).join(' '),reason:'Plane fanout failed'})
   }
  }
 }
 return {traces,objs,route,accept,fail,details,powerTaps,pads,N}
}
export function run(placement,config={}){
 const start=Date.now(),job=buildJob(placement,config)
 let edges=goals(placement.prefix,config)
 for(const edge of edges)job.route(edge)
 if(config.taps!==false)job.powerTaps()
 const {traces,fail,details}=job
 console.log('routed',traces.length,'failed',fail.length,'time',((Date.now()-start)/1000).toFixed(2),'s',measures(traces))
 return {...placement,traces,details,fail,config}
}
if(process.argv[1]?.endsWith('/route.mjs')){
 const config=JSON.parse(process.argv[3]||'{}')
 const result=run(load(process.argv[4]||'placement.json'),config)
 save(process.argv[2]||'trials/run.json',result)
}
