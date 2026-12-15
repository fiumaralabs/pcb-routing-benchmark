import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {verify,geometry} from './validate.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts} from './route.mjs'
import {localGroups,populate,reservations,probe} from './plan.mjs'
import {info,linkVia,reach,paired,escape,span,clusters,paths,asPort} from './breakout.mjs'
import {objects,trials,attach} from './close.mjs'

export function connectPlane(a,o,opts={}){
 const layer=tap(a).plane
 let r=opts.preplan??probe(a,o,{layer,noVip:!opts.vip})
 if(!r)return
 let q
 const width=opts.width??(a.ref==='U1'||a.net==='VIN'?.3:a.net==='GND'?.2:.18)
 for(const w of width>.1?[width,.1]:[width]){
   q=escape(a,o,{preplan:{...r,settings:{...r.settings,width:w}},layer})
   if(q&&(!q.t||!r.vip&&o.some(p=>p.kind==='pad'&&geometry(p,q.port)<.124)))q=undefined
   if(q)break
 }
 let t=q?.t??r.t
 return {t,v:elements(t).find(s=>s.kind==='via'),vip:r.vip,length:measures([t]).len}
}
export function localLink(a,targets,o,maxDistance,opts={}){
 const ts=targets.filter(b=>a.id!==b.id&&dist(a,b)<maxDistance&&a.layers.some(l=>b.layers.includes(l))).sort((p,q)=>dist(p,a)-dist(q,a))
 const layer=a.layers[0]
 const base={width:opts.width??.16,viaCost:1e6,layerCosts:layers.map(l=>l===layer?1000:1e6),signalLayers:[layer],turnCost:4500,reach:.85,maxIterations:4500,step:.025,onlyTop:layer==='top',hWeight:1.28}
 for(const b of ts.slice(0,opts.maxCandidates??7)){
   let e=paired(a,b)
   const tests=[base,{...base,width:.1,step:.025,diag:.05,clearance:.085},
     {...base,width:.1,step:.02,diag:.04,clearance:.084,reverse:true,maxIterations:7000},
     {...base,width:.1,step:.0125,diag:.025,clearance:.077,turnCost:2200,maxIterations:16000}]
   let t=reach(e,o,tests)
   if(t&&measures([t]).len<=maxDistance*1.35&&measures([t]).nv===0)return t
 }
}
export function joinIslands(d,ix,opts={}){
 const o=objects(d),pp=getPads(d.prefix)
 function accept(t){
  console.log(t.connection_name,t.link,measures([t]).len,measures([t]).nv)
  d.traces.push(t);o.push(...elements(t))
 }
 let failed=[]
 for(const [net,gr] of Object.entries(ix)){
   if(!['GND',...power].includes(net))continue
   const byId=list=>list.map(id=>pp.find(p=>p.id===id)).filter(p=>p)
   const connected=byId(gr[0])
   const remaining=[]
   for(let pids of gr.slice(1)){
    let group=byId(pids)
    let added=false
    for(let p of group){
      if(o.some(s=>s.net===net&&s.kind==='via'&&dist(s,p)<1.6)&&net!=='GND')continue
      const a=connectPlane(p,o,{vip:false})
      if(a){accept(a.t);added=true;break}
    }
    if(added)connected.push(...group)
    else remaining.push(group)
   }
   for(let group of remaining){
     const targets=connected.concat(o.filter(s=>s.net===net&&s.kind==='via').map(s=>asPort(s,net)))
     let t
     for(const a of group){
       t=localLink(a,targets,o,4.2)
       if(t)break
     }
     if(!t&&opts.vip){
       for(const a of group){
         t=connectPlane(a,o,{vip:true})?.t
         if(t)break
       }
     }
     if(t){accept(t);connected.push(...group)}
     else failed.push(group.map(point))
   }
 }
 console.log('pending',failed)
}
if(process.argv[1]?.endsWith('/planes.mjs')){
 const file=load(process.argv[2]||'trials/sig.json'),ix=load(process.argv[3]||'trials/remaining.json')
 joinIslands(file,ix,JSON.parse(process.argv[5]||'{}'))
 info(file)
 save(process.argv[4]||'trials/feed.json',file)
}
