import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge,resolver,makePoint,obstacles} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {verify,geometry} from './validate.mjs'
import {goals,tap,buildJob,attempts} from './route.mjs'
import {dense} from './density.mjs'
import {escape,paired} from './breakout.mjs'
export function busSolve(edges,o,config={}){
 const layer=config.layer??'bottom'
 const width=config.width??.16,step=config.step??.025
 const pts=edges.map(({a,b,net})=>{
  const pp=[a,b].map(p=>{let {x,y}=makePoint(p);return {x,y,layer}})
  return {name:net,nominalTraceWidth:width,pointsToConnect:config.reverse?pp.reverse():pp}
 })
 const all=pts.flatMap(c=>c.pointsToConnect)
 const bounds={minX:Math.max(-16.1,Math.min(...all.map(p=>p.x))-2.3),maxX:Math.min(16.1,Math.max(...all.map(p=>p.x))+2.3),minY:Math.max(-15.1,Math.min(...all.map(p=>p.y))-1.85),maxY:Math.min(15.1,Math.max(...all.map(p=>p.y))+1.85)}
 const names=edges.map(e=>e.net)
 const obs=obstacles(o.filter(p=>!names.includes(p.net)),'pair',bounds,{width,step,via:.3,drill:.15,diag:.05})
 const srj={layerCount:6,minTraceWidth:width,minViaDiameter:.3,minViaHoleDiameter:.15,obstacles:obs,bounds,connections:pts,buses:[{busId:'bus1',name:'USB',connectionNames:names}]}
 const settings={gridStep:step,clearance:config.clearance??.14,maxIterations:45000,viaCost:1e6,hWeight:config.hWeight??1.20,turnCost:config.turnCost??5800,layerCosts:layers.map(l=>l===layer?1000:1e6),busAttractionRadius:config.radius??.55,busAttractionBonus:config.bonus??3000}
 try{
  let res=resolver(srj,settings),oo=o.slice(),traces=[]
  if(res.length!==edges.length)throw Error('wrong count')
  for(const item of res){
   let e=edges.find(e=>e.net===item.connection_name)
   let t={...item,settings,viaDiameter:.3,viaDrill:.15,link:e.id,bus:names}
   let errs=verify(t,oo,{viaEdge:.14,signalLayers:[layer]})
   if(errs.length){if(config.log)console.log('invalid',errs[0]);return}
   oo.push(...elements(t))
   traces.push(t)
  }
  return traces
 }catch(err){if(config.log)console.log(String(err).slice(0,130))}
}
export function usb(job,cfg={}){
 let edges=goals(jobPlacement(job).prefix).filter(e=>e.net.includes('MODEM_USB_D'))
 let matches=[]
 for(const layer of cfg.layers??['bottom','top']){
  const o=job.objs.slice(),ts=[],ee=[]
  for(const e of edges){
   const b=isEdge(e.a)?e.a:e.b,a=b===e.a?e.b:e.a
   if(layer==='bottom'){
    let preplan=dense(a,o,{tests:[{width:.18,protect:.195,step:.025}]})
    let q=preplan&&escape(a,o,{preplan})
    if(!q)break
    ts.push(q.t);o.push(...q.els)
    ee.push(paired(q.port,b))
   }else ee.push(paired(a,b))
  }
  if(ee.length<2)continue
  for(const variant of cfg.tests??[{},{reverse:true},{step:.04,radius:.35},{step:.05,radius:.5,reverse:true,turnCost:3900},{step:.035,bonus:1300,radius:.35,hWeight:1.04},{step:.05,bonus:690,radius:1,turnCost:5300},{step:.05,bonus:940,radius:1,turnCost:5300,reverse:true},{width:.14,clearance:.12,radius:.4},{step:.04,width:.127,clearance:.1}]){
   let res=busSolve(ee,o,{layer,...variant,log:cfg.log})
   if(!res)continue
   const complete=ts.concat(res)
   const lengths=ee.map(e=>measures(complete.filter(t=>t.connection_name===e.net)).len)
   const skew=Math.abs(lengths[0]-lengths[1])
   const [aa,bb]=res.map(t=>elements(t))
   const gap=(s,others)=>{
    let n=1+Math.ceil(dist(s.a,s.b)*10),sum=0
    for(let i=0;i<n;i++){
     let h=(i+.5)/n
     let v={x:s.a.x*h+s.b.x*(1-h),y:s.a.y*h+s.b.y*(1-h),kind:'via'}
     sum+=Math.min(...others.map(w=>geometry(w,v)))-s.width
    }
    return sum/n*dist(s.a,s.b)
   }
   const mean=aa.reduce((u,s)=>u+gap(s,bb),0)/lengths[0]
   let m=measures(complete),score=m.len+skew*6+mean*5+m.turn*.12+m.nv*.16
   matches.push({score,lengths,mean,skew,layer,traces:complete,variant})
  }
 }
 if(!matches.length)return
 const best=matches.sort((a,b)=>a.score-b.score)[0]
 if(cfg.print)for(const {layer,lengths,skew,mean,variant} of matches)console.log(layer,lengths,skew.toFixed(3),mean.toFixed(3),JSON.stringify(variant))
 for(let t of best.traces)job.accept(t)
 return best
}
function jobPlacement(job){return job.placement}
if(process.argv[1]?.endsWith('/bus.mjs')){
 const file=load(process.argv[2]||'trials/bplan.json'),job=buildJob(file);job.placement=file
 let best=usb(job,{print:true,log:true})
 if(best)console.log(best.traces.map(t=>[t.link,t.route.map(p=>[p.x,p.y])]).flat().map(x=>JSON.stringify(x)).join('\n'))
}
