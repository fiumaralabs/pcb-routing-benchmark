// Independent rule gate for complete (unmodified) tscircuit router solutions.
import {isRF,frame,dist} from './board'
const pointSeg=(p,a,b)=>{
 const dx=b.x-a.x,dy=b.y-a.y
 const u=Math.max(0,Math.min(1,((p.x-a.x)*dx+(p.y-a.y)*dy)/(dx*dx+dy*dy||1)))
 return Math.hypot(p.x-a.x-u*dx,p.y-a.y-u*dy)
}
function side(p,a,b){return (b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x)}
function segDist(a,b,c,d){
 if(side(a,c,d)*side(b,c,d)<0&&side(c,a,b)*side(d,a,b)<0)return 0
 return Math.min(pointSeg(a,c,d),pointSeg(b,c,d),pointSeg(c,a,b),pointSeg(d,a,b))
}
export function ptBox(p,b){
 return Math.hypot(Math.max(0,Math.abs(p.x-b.x)-b.w/2),Math.max(0,Math.abs(p.y-b.y)-b.h/2))
}
function lineBox(a,b,r){
 const ax=Math.abs(a.x-r.x)-r.w/2,bx=Math.abs(b.x-r.x)-r.w/2
 const ay=Math.abs(a.y-r.y)-r.h/2,by=Math.abs(b.y-r.y)-r.h/2
 if((ax<=0&&ay<=0)||(bx<=0&&by<=0))return 0
 const minX=r.x-r.w/2,maxX=r.x+r.w/2,minY=r.y-r.h/2,maxY=r.y+r.h/2
 if(a.x===b.x||a.y===b.y)return Math.hypot(Math.max(0,minX-Math.max(a.x,b.x),Math.min(a.x,b.x)-maxX),
                      Math.max(0,minY-Math.max(a.y,b.y),Math.min(a.y,b.y)-maxY))
 const p=[{x:minX,y:minY},{x:maxX,y:minY},{x:maxX,y:maxY},{x:minX,y:maxY}]
 return Math.min(...p.map((c,i)=>segDist(a,b,c,p[(i+1)%4])))
}
function feature(a,b,layer,rad,drill,net,own){
 return {a,b,layer,rad,drill,net,own,minX:Math.min(a.x,b.x)-rad,maxX:Math.max(a.x,b.x)+rad,minY:Math.min(a.y,b.y)-rad,maxY:Math.max(a.y,b.y)+rad}
}
export function traceFeatures(t){
 const net=t.connection_name
 let a,fs=[]
 for(const p of t.route){
   if(p.route_type==='via'){
      fs.push(feature(p,p,null,(p.via_diameter??t.viaDiameter??.3)/2,(p.via_hole_diameter??t.viaHoleDiameter??.15)/2,net,t));a=null
   }else{
      if(a)fs.push(feature(a,p,p.layer,p.width/2,0,net,t))
      a=p
   }
 }
 return fs
}
export function padFeatures(obstacles){
 return obstacles.map(o=>{
    const f=feature(o.center,o.center,o.layers[0],0,0,o.connectedTo[0],o)
    const w=o.width,h=o.height
    return {...f,layer:o.layers.length>1?null:f.layer,box:{...o.center,w,h},minX:f.minX-w/2,maxX:f.maxX+w/2,minY:f.minY-h/2,maxY:f.maxY+h/2,keepout:o.keepout}
 })
}
function clear(a,b){
  return Math.max(a.rad+b.rad+(isRF(a.net)||isRF(b.net)?.15:.1),
   a.drill?a.drill+b.rad+.2:0,b.drill?b.drill+a.rad+.2:0)
}
export function verify(t,existing,allowVIP=false){
 const fs=traceFeatures(t),within=.000002
 for(const a of fs){
    if(a.minX<frame.minX+.25-within||a.maxX>frame.maxX-.25+within||a.minY<frame.minY+.25-within||a.maxY>frame.maxY-.25+within)return 'edge'
    for(const b of existing){
      if(a.layer&&b.layer&&a.layer!==b.layer||a.maxX+.235<b.minX||a.minX-.235>b.maxX||a.maxY+.235<b.minY||a.minY-.235>b.maxY)continue
      if(a.net===b.net){
        if(a.drill&&b.drill&&dist(a.a,b.a)+within<a.drill+b.drill+.2)return 'drill'
        if(a.drill&&b.box&&(!allowVIP||b.layer===null)&&ptBox(a.a,b.box)<a.rad+.03-within)return 'VIP'
        continue
      }
      const req=b.keepout?a.rad:clear(a,b)
      const d=b.box?lineBox(a.a,a.b,b.box):segDist(a.a,a.b,b.a,b.b)
      if(d+within<req)return (b.keepout?'keepout':b.net)+' '+d.toFixed(5)+' < '+req.toFixed(5)
    }
 }
 for(const a of fs)for(const b of fs)if(a.drill&&b.drill&&a!==b&&dist(a.a,b.a)<a.drill+b.drill+.2-within)return 'self drill'
 return null
}
