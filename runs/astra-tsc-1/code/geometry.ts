import {placedPads,parts,dist,layers,rot,plus,isRF,short,netclasses,classes,frame,board,rnd} from './board'
export const point=(p,layer=p.layer??'top')=>({x:p.x,y:p.y,layer})
export const rect=(p,w,h,ls,net='',extra={})=>({type:'rect',center:{x:p.x,y:p.y},width:w,height:h,layers:ls,connectedTo:net?[net]:[],...extra})
export const isolate=p=>p.net
export const within=(o,b)=>o.center.x-o.width/2<=b.maxX&&o.center.x+o.width/2>=b.minX&&o.center.y-o.height/2<=b.maxY&&o.center.y+o.height/2>=b.minY
export function padObs(components){
  const obs=[]
  for(const c of components){
   for(const p of c.pads.filter(p=>p.layers.length)){
    const o=rect(p.bb,p.bb.w,p.bb.h,p.layers,p.net,{obstacleId:p.id,componentId:p.ref,connectedTo:[p.net,p.id]})
    obs.push(o)
   }
   for(const poly of c.keepouts){
    // Exact rectangular decomposition of the orthogonal U.FL rule areas.
    const ys=[...new Set(poly.map(q=>q.y))].sort((a,b)=>a-b)
    for(let i=1;i<ys.length;i++){
       let y=(ys[i-1]+ys[i])/2,xs=[]
       for(let j=0;j<poly.length;j++){
         const a=poly[j],b=poly[(j+1)%poly.length]
         if((a.y>y)!=(b.y>y))xs.push(a.x)
       }
       xs.sort((a,b)=>a-b)
       for(let j=1;j<xs.length;j+=2){
        const x=(xs[j-1]+xs[j])/2
        obs.push(rect({x,y},xs[j]-xs[j-1],ys[i]-ys[i-1],['top'],'',{obstacleId:c.ref+'_keep_'+i+'_'+j,keepout:true}))
       }
    }
   }
  }
  return obs
}
export function traceObs(t,step=.125){
  const net=t.connection_name,obs=[]
  let prev
  for(const p of t.route){
    if(p.route_type==='via'){
       const d=p.outer_diameter??t.viaDiameter??.3
       obs.push(rect(p,d,d,layers,net,{via:true,drill:p.hole_diameter??t.viaHoleDiameter??.15}))
       prev=null
       continue
    }
    if(prev){
      const dx=p.x-prev.x,dy=p.y-prev.y
      const count=Math.max(1,Math.ceil(Math.min(Math.abs(dx),Math.abs(dy))/step))
      const w=p.width
      for(let j=0;j<count;j++){
        const s=(j+.5)/count
        obs.push(rect({x:prev.x+s*dx,y:prev.y+s*dy},w+Math.abs(dx)/count,w+Math.abs(dy)/count,[p.layer],net))
      }
    }
    prev=p
  }
  return obs
}
export function stats(traces){
 const s={vias:0,length:0,bends:0,segments:0,layers:{},nets:{}}
 for (const t of traces){
   let prev=null
   const n=short(t.connection_name)
   const byNet=s.nets[n]??={vias:0,length:0,layers:[],widths:[]}
   for (const p of t.route){
    if(p.route_type==='via'){s.vias++;byNet.vias++;prev=null;continue}
    if(prev && dist(p,prev)>.000001){
      const d=dist(p,prev);s.length+=d;byNet.length+=d;s.segments++
      s.layers[p.layer]=(s.layers[p.layer]??0)+d
      if(!byNet.widths.includes(p.width))byNet.widths.push(p.width)
      if(!byNet.layers.includes(p.layer))byNet.layers.push(p.layer)
    }
    prev=p
   }
 }
 s.length=rnd(s.length)
 return s
}
export function makeBoard(solution){
 const components=placedPads(solution.pack)
 const pads=components.flatMap(c=>c.pads.filter(p=>p.layers.length))
 const names=Object.groupBy(pads,p=>p.net)
 const index=Object.fromEntries(pads.map(p=>[p.id,p]))
 return {components,board,pads,names,index,obstacles:padObs(components)}
}
