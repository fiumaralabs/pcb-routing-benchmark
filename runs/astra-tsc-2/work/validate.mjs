import {dist,rf,layers} from './board.mjs'
import {elements} from './rlib.mjs'
const ppDist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
function ptRect(p,r){
 return Math.hypot(Math.max(0,Math.abs(p.x-r.x)-r.w/2),Math.max(0,Math.abs(p.y-r.y)-r.h/2))
}
function ptWire(p,{a,b}){
 const x=b.x-a.x,y=b.y-a.y
 let t=Math.max(0,Math.min(1,((p.x-a.x)*x+(p.y-a.y)*y)/(x*x+y*y)))
 return Math.hypot(a.x+t*x-p.x,a.y+t*y-p.y)
}
function cross(a,b,c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)}
function wireDist(s,t){
 if(cross(s.a,s.b,t.a)*cross(s.a,s.b,t.b)<0&&cross(t.a,t.b,s.a)*cross(t.a,t.b,s.b)<0)return 0
 return Math.min(ptWire(s.a,t),ptWire(s.b,t),ptWire(t.a,s),ptWire(t.b,s))
}
function rectWire(o,s){
 const dx=s.b.x-s.a.x,dy=s.b.y-s.a.y
 let best=Math.min(ptRect(s.a,o),ptRect(s.b,o))
 if(best===0)return 0
 const rx1=o.x-o.w/2,rx2=o.x+o.w/2,ry1=o.y-o.h/2,ry2=o.y+o.h/2
 if(!dx||!dy){
  let x=Math.max(0,rx1-Math.max(s.a.x,s.b.x),Math.min(s.a.x,s.b.x)-rx2)
  let y=Math.max(0,ry1-Math.max(s.a.y,s.b.y),Math.min(s.a.y,s.b.y)-ry2)
  return Math.hypot(x,y)
 }
 let ax=(rx1-s.a.x)/dx,bx=(rx2-s.a.x)/dx,ay=(ry1-s.a.y)/dy,by=(ry2-s.a.y)/dy
 if(Math.max(0,Math.min(ax,bx),Math.min(ay,by))<=Math.min(1,Math.max(ax,bx),Math.max(ay,by)))return 0
 for(let x of [rx1,rx2])for(let y of [ry1,ry2])best=Math.min(best,ptWire({x,y},s))
 return best
}
export function geometry(o,s){
 if(o.kind==='wire')return s.kind==='wire'?wireDist(o,s):ptWire(s,o)
 if(o.kind==='via')return s.kind==='wire'?ptWire(o,s):ppDist(o,s)
 return s.kind==='wire'?rectWire(o,s):ptRect(s,o)
}
const size=o=>o.kind==='wire'?o.width/2:o.kind==='via'?o.d/2:0
function limits(s){
 let r=size(s)
 if(s.kind==='wire')return {x:(s.a.x+s.b.x)/2,y:(s.a.y+s.b.y)/2,w:Math.abs(s.a.x-s.b.x)+2*r,h:Math.abs(s.a.y-s.b.y)+2*r}
 else return {x:s.x,y:s.y,w:s.w||2*r,h:s.h||2*r}
}
export function verify(t,objects,{viaEdge=.14,rfClear=.15,signalLayers=['top','inner2','bottom'],extra=0}={}){
 let list=elements(t),issues=[],net=t.connection_name,other=[]
 for(let s of list){
  const bb=limits(s),r=size(s)
  if(Math.abs(bb.x)+bb.w/2>16.25+.000001||Math.abs(bb.y)+bb.h/2>15.25+.000001)issues.push(['edge',s.kind])
  if(s.kind==='wire'&&!signalLayers.includes(s.a.layer))issues.push(['wrong_layer',s.a.layer])
  for(let o of objects.concat(other)){
   if(s.kind==='wire'&&!o.layers.includes(s.a.layer))continue
   const same=o.net===net
   if(same&&(s.kind==='wire'||o.kind==='wire'))continue
   const bx=o.bbox??(o.bbox=limits(o))
   if(Math.abs(bx.x-bb.x)>(bb.w+bx.w)/2+.36||Math.abs(bx.y-bb.y)>(bb.h+bx.h)/2+.36)continue
   const d=geometry(o,s)
   let clearance=rf.has(net)||rf.has(o.net)?rfClear:.1
   let minDist=r+size(o)+clearance+extra
   if(s.kind==='via')minDist=Math.max(minDist,s.hole/2+.2+size(o))
   if(o.kind==='via')minDist=Math.max(minDist,o.hole/2+.2+r)
   if(same&&o.kind==='via')minDist=(s.hole+o.hole)/2+.201
   if(same&&o.kind==='pad')minDist=viaEdge
   if(o.kind==='rule')minDist=r
   if(d+1e-6<minDist)issues.push([s.kind,o.kind,o.id||o.net||o.ref,+d.toFixed(5),+minDist.toFixed(5)])
  }
  if(s.kind==='via')other.push(s)
 }
 return issues
}
