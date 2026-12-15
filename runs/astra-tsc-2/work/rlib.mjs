import {KiCadRoutingToolsAutorouter as Router} from '@tscircuit/krt-wasm'
import {layers,raw,parts,getPads,rectOf,dist,mst,nets,rf,power,round,board,localToWorld} from './board.mjs'
import fs from 'node:fs'

export const load=path=>JSON.parse(fs.readFileSync(path))
export const save=(path,obj)=>fs.writeFileSync(path,JSON.stringify(obj,null,1))
export function elements(t){
 const list=[]
 let prev
 for(const p of t.route){
  if(p.route_type==='via'){
   list.push({kind:'via',net:t.connection_name,x:p.x,y:p.y,d:t.viaDiameter,hole:t.viaDrill,layers})
   prev=null
  }else{
   if(prev&&dist(p,prev)>.000001){
    if(prev.layer!==p.layer)throw Error('Missing layer change')
    list.push({kind:'wire',a:prev,b:p,net:t.connection_name,layers:[p.layer],width:p.width})
   }
   prev=p
  }
 }
 return list
}
export function measures(ts){
 let len=0,nv=0,seg=0,turn=0
 for(const t of ts){
  let wired=false
  for(const item of elements(t)){
   if(item.kind==='via'){nv++;wired=false}
   else {len+=dist(item.a,item.b);seg++;if(wired)turn++;wired=true}
  }
 }
 return {len:round(len),nv,seg,turn}
}
export const isEdge=p=>p.ref==='J20'&&p.drill>0
export const point=p=>p.ref+'.'+p.number
export const label=p=>p.ref?p.id:p.layer
export const routeId=e=>e.a.id+' ~ '+label(e.b)
export function makePoint(p){
 if(p.fromVia)return {x:p.x,y:p.y,layers};
 if(isEdge(p)){
   // Endpoint sits on the exposed in-board portion of the oblong land.
   return {x:p.x-Math.sign(p.x)*(p.w>p.h?.62:0),y:p.y-Math.sign(p.y)*(p.h>p.w?.62:0),layers:p.layers}
 }
 return {x:p.x,y:p.y,layer:p.layer||p.layers[0]}
}
export function padObs(prefix){
 const pads=getPads(prefix)
 let all=pads.map(p=>({kind:'pad',net:p.net,ref:p.ref,id:p.id,layers:p.layers,...(p.envelope||{x:p.x,y:p.y,w:p.w,h:p.h})}))
 // Decompose the three identical footprint track/via keepouts into rectangles.
 for(const c of prefix){
  if(!['J10','J1','J2'].includes(c.componentId))continue
  for(const box of [[-2,-1,2,1.1],[-2,-2.05,-.5,-1],[.5,-2.05,2,-1]]){
   all.push({kind:'rule',ref:c.componentId,layers:['top'],...rectOf(box,c)})
  }
 }
 return all
}
export function obstacles(objs,net,bounds,opts){
 const {minX,minY,maxX,maxY}=bounds
 let output=[]
 const add=(x,y,w,h,ls,delta=0)=>{
  w=Math.max(w+2*delta,.002)
  h=Math.max(h+2*delta,.002)
  if(x+w/2<minX-.55||x-w/2>maxX+.55||y+h/2<minY-.55||y-h/2>maxY+.55)return
  output.push({type:'rect',center:{x,y},width:w,height:h,layers:ls,connectedTo:[]})
 }
 const {width,step,via,edgeClear=0,margin=0,protect=.195,rfSpace=.15,viaMask='inner4'}=opts
 const rfNet=rf.has(net)
 for(const o of objs){
  const same=o.net===net
  const clear=rfNet||rf.has(o.net)?rfSpace:.10
  // Different-layer mask is a KRT obstacle for through vias only. Ordinary traces
  // are routed on signal layers. This lets KRT escape pads without drilling them.
  const padInfl=clear-.1+margin
  const viaGuard=via/2+(opts.drill||.15)/2
  const viaRadius=Math.max(via/2,(opts.drill||.15)/2+.10)
  const extraVia=viaRadius-.15+padInfl+(opts.vmargin??0)
  switch(o.kind){
   case 'rule': add(o.x,o.y,o.w,o.h,o.layers,-.075);break
   case 'pad':
    if(same){
     if(protect>0||o.ref==='J20')add(o.x,o.y,o.w,o.h,[viaMask],(o.ref==='J20'?.23:protect)-.25)
    }else{
     add(o.x,o.y,o.w,o.h,o.layers,padInfl)
     if(extraVia>padInfl+.001)add(o.x,o.y,o.w,o.h,[viaMask],extraVia)
    }
    break
   case 'via':{
    const size=opts.roundMask?o.d-.022:2*Math.max(o.d/2,o.hole/2+.1)
    if(!same)add(o.x,o.y,size,size,layers,padInfl)
    const spacing=same?.2+(o.hole+opts.drill)/2:Math.max(o.d/2+viaRadius+clear,size/2+via/2+clear)
    add(o.x,o.y,.001,.001,[viaMask],spacing-.25+(opts.vmargin??0)-(opts.roundMask?.06:0))
    break
   }
   case 'wire':{
    if(same)break
    let {a,b,width:w}=o
    if(Math.max(a.x,b.x)<minX-.75||Math.min(a.x,b.x)>maxX+.75||Math.max(a.y,b.y)<minY-.75||Math.min(a.y,b.y)>maxY+.75)break
    let dx=b.x-a.x,dy=b.y-a.y
    let n=dx*dy===0?1:Math.ceil(Math.max(Math.abs(dx),Math.abs(dy))/(opts.diag??.08))
    for(let i=0;i<n;i++){
     let x=a.x+dx*(i+.5)/n,y=a.y+dy*(i+.5)/n
     let sx=w+Math.abs(dx)/n,sy=w+Math.abs(dy)/n
     add(x,y,sx,sy,o.layers,padInfl)
     if(extraVia>padInfl+.001)add(x,y,sx,sy,[viaMask],extraVia)
    }
    break
   }
  }
 }
 return output
}
const XY=(p,q,margin,d)=>d>0?Math.max(p,q)+margin:Math.min(p,q)-margin
export const resolver=(json,options)=>new Router(json,options).solveSync()
export function solveEdge(edge,objs,settings={}){
 const net=edge.a.net
 const {width=.127,step=.04,reach=2.3,clearance=.1,turnCost=4500,hWeight=1.22,viaCost=58000,
  layerCosts=[1000,200000,1100,200000,200000,1120],via=.3,drill=.15,maxIterations=180000,onlyTop=false}=settings
 let a=makePoint(edge.a),b=makePoint(edge.b)
 if(settings.reverse)[a,b]=[b,a]
 if(onlyTop)for(const p of [a,b]){delete p.layers;p.layer='top'}
 const margin=.256+width/2
 const xlim=board.width/2-margin,ylim=board.height/2-margin
 const bounds={minX:Math.max(-xlim,XY(a.x,b.x,reach,-1)),maxX:Math.min(xlim,XY(a.x,b.x,reach,1)),minY:Math.max(-ylim,XY(a.y,b.y,reach,-1)),maxY:Math.min(ylim,XY(a.y,b.y,reach,1))}
 const opts={...settings,step,width,via,drill}
 const obs=obstacles(objs,net,bounds,opts)
 const srj={layerCount:6,minTraceWidth:width,minViaDiameter:via,minViaHoleDiameter:drill,obstacles:obs,bounds,connections:[{name:net,nominalTraceWidth:width,pointsToConnect:[a,b]}]}
 const params={gridStep:step,clearance,maxIterations,viaCost,hWeight,turnCost,layerCosts,
  layerDirectionPreferences:settings.pref,directionPreferenceCost:settings.prefCost??0,trackMargin:0}
 try{
  const result=resolver(srj,params)
  if(result.length!==1)throw Error('KRT returned '+result.length+' traces')
  const t={...result[0],viaDiameter:via,viaDrill:drill,link:routeId(edge),settings}
  if(!t.route.length)throw Error('Empty KRT route')
  if(onlyTop&&t.route.some(p=>p.layer!=='top'))return {error:'KRT changed layers on a top-only connection'}
  return {t}
 }catch(e){return {error:String(e)}}
}
