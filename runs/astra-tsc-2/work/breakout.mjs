import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {verify,geometry} from './validate.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts} from './route.mjs'
import {localGroups,populate,reservations,probe} from './plan.mjs'
import fs from 'node:fs'

export const asPort=(p,n)=>({x:p.x,y:p.y,id:'land@'+p.x+','+p.y,fromVia:true,net:n,layers,ref:'via'})
export function escape(a,obs,opts={}){
 if(isEdge(a)||a.fromVia)return {port:a}
 const layer=opts.layer??'inner3'
 let r=opts.preplan||probe(a,obs,{layer})
 if(!r)return
 // A local KRT solve determines the via site. Ask the same router for the
 // pad-to-site fanout; the next SRJ solve starts at the resulting through via.
 const v=r.v
 const e=tap(a,layer)
 e.b.x=v.x;e.b.y=v.y
 const params={...r.settings,layerCosts:layers.map(l=>l===a.layers[0]?1000:l===layer?8000:1e6)}
 const tests=[params,{...params,width:.1,step:.025,clearance:.085},{...params,width:.1,step:.0125,clearance:.074}]
 for(const s of tests){
   const {t}=solveEdge(e,obs,s)
   if(!t)continue
   const els=elements(t)
   const site=els.at(-1)
   if(!site||site.kind!=='via'||els.filter(el=>el.kind==='via').length>1)continue
   if(verify(t,obs,{viaEdge:0,signalLayers:[a.layers[0],layer]}).length>0)continue
   t.fanout={id:a.id,probe:r.t}
   return {port:asPort(site,a.net),t,els}
 }
}
export function reach(e,obs,tests,log=false){
 for(const [i,s] of tests.entries()){
  let {t,error}=solveEdge(e,obs,s)
  if(!t){if(log)console.log('no route',i,error.slice(0,90));continue}
  const bad=verify(t,obs,{signalLayers:s.signalLayers??['top','inner2','bottom'],viaEdge:Math.min(.135,s.protect??.135)})
  if(bad.length){if(log)console.log('invalid',i,bad[0]);continue}
  return t
 }
}
export const busLayers=['top','inner2','inner3','bottom']
export function span(e,obs,opts={}){
 const width=opts.width??.1
 const cost=opts.cost??42000
 const extra=opts.overflow??1550
 const possible=[1000,1e6,1030,extra,1e6,1070]
 const base={width,viaCost:cost,turnCost:5100,layerCosts:possible,signalLayers:busLayers,hWeight:1.28,step:.05,reach:2.5,maxIterations:54000,clearance:.095,protect:.14}
 const trials=opts.trials??[
  base,
  {...base,step:.04,turnCost:3700,hWeight:1.43,viaCost:28000,reverse:true,clearance:.082,reach:3.3},
  {...base,step:.025,clearance:.085,turnCost:2800,hWeight:1.52,viaCost:22500,diag:.05,reach:2.6,maxIterations:90000},
  {...base,step:.025,clearance:.073,turnCost:3600,hWeight:1.38,viaCost:20000,diag:.04,reverse:true,reach:3.5,maxIterations:115000},
 ]
 return reach(e,obs,trials,opts.log)
}
export function paired(a,b){return {a,b,net:a.net,id:routeId({a,b}),d:dist(a,b)}}
export function linkVia(a,b,obs,opts={}){
 let aa=escape(a,obs,{preplan:opts.plana})
 if(!aa){if(opts.log)console.log('NO escape',a.id);return}
 let obj=aa.els?obs.concat(aa.els):obs
 let bb=escape(b,obj,{preplan:opts.planb})
 if(!bb){if(opts.log)console.log('NO escape',b.id);return}
 let used=bb.els?obj.concat(bb.els):obj
 const ed=paired(aa.port,bb.port)
 const t=span(ed,used,opts)
 if(!t)return
 let traces=[aa.t,bb.t,t].filter(Boolean)
 return {traces,v:measures(traces),e:ed}
}
export function clusters(pp,traces,net){
 let groups=pp.filter(p=>p.net===net).map(p=>[p])
 for(let t of traces.filter(t=>t.connection_name===net)){
  const [a,b]=t.link.split(' ~ ')
  let links=t.pair||[a,b]
  if(t.fanout)links=[t.fanout.id]
  let connected=groups.filter(g=>g.some(p=>links.includes(p.id)))
  let merged=connected.flat()
  for(let v of elements(t).filter(p=>p.kind==='via'))merged.push(asPort(v,net))
  groups=groups.filter(g=>!connected.includes(g))
  if(merged.length)groups.push(merged)
 }
 return groups
}
export function paths(groupA,groupB){
 const list=groupA.flatMap(p=>groupB.map(q=>paired(p,q)))
 const cost=e=>e.d+2*(Number(!(e.a.fromVia||isEdge(e.a)))+Number(!(e.b.fromVia||isEdge(e.b))))
 return list.sort((a,b)=>cost(a)-cost(b))
}
export function info(p){
 let obs=padObs(p.prefix),vias=[]
 const pads=getPads(p.prefix)
 for(let t of p.traces){
  for(const s of elements(t)){
   if(s.kind!=='via')continue
   const near=obs.find(o=>o.kind==='pad'&&geometry(o,s)<s.hole/2+.05)
   if(near)vias.push(near.id)
  }
 }
 const remaining=Object.keys(nets(pads)).filter(n=>n!=='GND'&&!power.includes(n)&&clusters(pads,p.traces,n).length>1)
 console.log('Traces',p.traces.length,measures(p.traces),'VIP',vias.length,vias.join(' '),'open signals',remaining.length,remaining.map(n=>n.split('/').pop()).join(' '))
}
if(process.argv[1]?.endsWith('/breakout.mjs')){
 const input=load(process.argv[2]||'trials/auto.json')
 const o=padObs(input.prefix),pp=getPads(input.prefix),traces=input.traces
 for(const t of traces)o.push(...elements(t))
 const ix=process.argv[4]||''
 info(input)
 for(const {net,id} of input.fail){
   if(power.includes(net))continue
   if(ix&&!net.includes(ix))continue
   let gr=clusters(pp,traces,net)
   if(gr.length<2)continue
   const pairs=gr.flatMap((g,i)=>gr.slice(i+1).flatMap(h=>paths(g,h))).sort((a,b)=>a.d-b.d)
   const byDist=paths(gr[0],gr[1])
   let tic=Date.now(),result
   for(const e of (gr.length>2?pairs:byDist).slice(0,4)){
    console.log('TRY',net,e.id)
    result=linkVia(e.a,e.b,o,{log:true})
    if(result)break
   }
   if(result){
     console.log('OK',net,result.v,Date.now()-tic)
     for(const t of result.traces){o.push(...elements(t));traces.push(t)}
   }else console.log('NO',net,Date.now()-tic)
 }
 info(input)
 save(process.argv[3]||'trials/more.json',input)
}
