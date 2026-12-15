const TAU=Math.PI*2, rad=Math.PI/180, sin=Math.sin,cos=Math.cos, lerp=(a,b,t)=>a+(b-a)*t,
 sat=t=>Math.max(0,Math.min(1,t)), smooth=x=>x*x*(3-2*x), S=(a,b,t)=>smooth(sat((t-a)/(b-a))),
 ease=t=>t<.5?4*t*t*t:1-4*(1-t)**3, phased=(a,b,t)=>ease(sat((t-a)/(b-a))),
 layer=['#ff399e','#48efff','#12ecd6','#bd75ff','#6972ff','#288aff'],
 ink='#f7f5ff',lilac='#b298ff',mint='#57f4d0',gold='#ffd177',dim='#b9b6cf',pink='#ff65af'
function surface(w,h=w){let e=document.createElement('canvas');e.width=w;e.height=h;return e.getContext('2d',{willReadFrequently:true})}
function line(c,x,y,u,v,col,w){c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.strokeStyle=col;c.lineWidth=w;c.stroke()}
function circ(c,x,y,r,col,w=0){c.beginPath();c.arc(x,y,r,0,TAU); if(w){c.lineWidth=w;c.strokeStyle=col;c.stroke()}else{c.fillStyle=col;c.fill()}}
function radial(col){
 let c=surface(128),r=c.createRadialGradient(64,64,0,64,64,64)
 for(let [t,a] of [[0,'ff'],[.14,'a0'],[.38,'44'],[.65,'16'],[1,'00']])r.addColorStop(t,col+a)
 c.fillStyle=r;c.fillRect(0,0,128,128);return c.canvas
}
const violetGlow=radial('#783cff'), amber=radial('#ffa443'), ice=radial('#47eeff'), sparks=layer.map(radial)
function glow(c,img,x,y,r,a){
 let prev=c.globalAlpha;c.globalAlpha=prev*sat(a);c.globalCompositeOperation='lighter'
 c.drawImage(img,x-r,y-r,2*r,2*r);c.globalCompositeOperation='source-over';c.globalAlpha=prev
}
function path(rings){
 let p=new Path2D()
 for(let ring of rings){p.moveTo(...ring[0]);for(let i=1;i<ring.length;i++)p.lineTo(...ring[i]);p.closePath()}
 return p
}
function pads(f){
 let p=new Path2D(),holes=new Path2D(),bottom=new Path2D()
 for(let d of f.pads){
  let [x,y]=d.pos,[w,h]=d.size
  if(d.polygon)p.addPath(path(d.polygon))
  else{
   let q=new Path2D()
   q.roundRect(-w/2,-h/2,w,h,[0,2].includes(d.shape)?Math.min(w,h)/2:d.shape==4?d.radius:0)
   ;(d.layer.includes(0)?p:bottom).addPath(q,new DOMMatrix().translate(x,y).rotate(d.angle))
  }
  if(d.drill){holes.moveTo(x+d.drill/2,y);holes.arc(x,y,d.drill/2,0,TAU)}
 }
 f.metal=p;f.bottom=bottom;f.holes=holes;f.shell=path(f.body)
}
function prepare(g){
 let ring=g.outline[0],extent=k=>ring.map(p=>p[k])
 g.x=Math.min(...extent(0))+16.5;g.y=Math.min(...extent(1))+15.5
 g.rim=path(g.outline)
 for(let z of g.zones)z.path=path(z.polys)
 g.footprints.forEach((f,i)=>{
  pads(f)
  let [x,y]=f.start
  f.u=(x-223.5)*.077;f.v=(y-161)*.074
  f.size=y<30?.68:y<55?.85:1.04
  if(y<30){f.v=-10.3;f.u*=.96}
  if(f.ref=='U3'){f.size=.275;f.u=-10.37}
  if(['U5','U8','U10'].includes(f.ref))f.size=.387
  if(f.ref=='L1')f.size=.58
  if(y>30&&y<55)f.v=-6.32
  if(f.ref=='C2'||f.ref=='C3')f.size=.68
  f.begin=.71*(i/77); f.duration=.29
 })
 let total=0
 for(let t of g.tracks){t.a=total;total+=t.length+.32;t.b=total}
 for(let t of g.tracks){t.a=t.a/total*.963;t.b=t.b/total*.963+.037}
 for(let v of g.vias){
  let best=Infinity,at=0
  for(let t of g.tracks){
   let d=Math.min(...[t.start,t.end].map(([x,y])=>Math.hypot(x-v.pos[0],y-v.pos[1])))
   if(v.frame!=null&&t.frame!=null)d+=Math.abs(t.frame-v.frame)*2
   if(t.net!==v.net)d+=1
   if(d<best){best=d;at=(t.a+t.b)/2}
  }
  v.at=Math.max(0,Math.min(.978,at))
 }
 g.cache={}
 return g
}
function cache(g,key,scale,draw){
 if(!g.cache[key]){
  let c=surface(scale*40);c.scale(scale,scale);c.translate(20-g.x,20-g.y);c.lineJoin='round';c.lineCap='round'
  draw(c);g.cache[key]=c.canvas
 }
 return g.cache[key]
}
function put(c,g,img){c.drawImage(img,g.x-20,g.y-20,40,40)}
function base(c,g,tiny){
 let x=g.x-16.5,y=g.y-15.5
 let grad=c.createLinearGradient(x,y,x+30,y+30)
 grad.addColorStop(0,'#1c1732');grad.addColorStop(.42,'#100d20');grad.addColorStop(1,'#19152e')
 c.fillStyle=grad;c.fill(g.rim)
 for(let [color,w] of [['#662cff08',2.52],['#662cff12',1.45],['#9046ff26',.72],['#9b57ff99',.24],['#d5a6ff',tiny?.105:.065]]){
  c.strokeStyle=color;c.lineWidth=w;c.stroke(g.rim)
 }
 if(!tiny)for(let i=1;i<33;i++)for(let j=1;j<31;j++)c.fillStyle='#b9a2ff40',c.fillRect(x+i-.022,y+j-.022,.044,.044)
}
function component(c,f,tiny){
 if(f.ref!='J20'){
  c.fillStyle='#241e3938';c.fill(f.shell)
  c.strokeStyle=tiny?'#9186bb8c':'#a390d086';c.lineWidth=tiny?.065:.036;c.stroke(f.shell)
 }
 if(tiny)c.fillStyle='#ffcb70'
 else{
  let [x,y]=f.end,d=f.ref=='J20'?19:Math.max(.7,Math.sqrt(f.pads.length)*.62)
  let m=c.createLinearGradient(x-d,y-.6*d,x+d,y+.6*d)
  for(let [at,col] of [[0,'#e29337'],[.32,'#ffde8a'],[.55,'#ffbf57'],[.8,'#e9983c'],[1,'#ffda83']])m.addColorStop(at,col)
  c.fillStyle=m
 }
 c.fill(f.metal);c.fillStyle="#cd9b564a";c.fill(f.bottom)
 if(!tiny){
  c.strokeStyle='#ffeab0';c.lineWidth=.035;c.stroke(f.metal)
 }
 c.fillStyle='#100c1e';c.fill(f.holes)
}
function place(c,g,q,t,tiny){
 g.footprints.forEach((f,i)=>{
  let fixed=f.ref=='J20',p=fixed?1:(q-f.begin)/f.duration
  let [x,y,angle]=f.end
  let dx=g.x+f.u+.29*sin(t*1.6+i*7)-x,dy=g.y+f.v+.31*cos(t*1.88+i*9)-y
  let turn=((f.start[2]-angle+540)%360-180)*rad
  if(fixed){
   c.save();let s=.97+.03*S(0,.3,q)
   c.translate(x,y);c.scale(s,s);c.rotate(-.019*(1-S(0,.3,q)));c.translate(-x,-y);component(c,f,tiny);c.restore();return
  }
  if(p<1){
   for(let j=tiny?2:4;j>=0;j--){
    let u=1-ease(sat(p-j*.033))
    if(j&&u>=1)continue
    let s=lerp(1,f.size,u)
    c.save();c.translate(x+dx*u,y+dy*u);c.rotate(u*(turn+.1*sin(t+i*13)));c.scale(s,s);c.translate(-x,-y)
    if(j)c.globalAlpha*=.15*(1-j/5)
    component(c,f,tiny);c.restore()
   }
  }else component(c,f,tiny)
  if(p>.73&&p<1.58)glow(c,amber,x,y,Math.min(8,2+Math.sqrt(f.pads.length)*.58),.7*S(.73,1,p)*(1-S(1,1.58,p)))
 })
}
function copper(c,t,u,tiny,hot=0){
 let [x,y]=t.start,[a,b]=t.end, n=t.layer
 let w=Math.max(t.width,tiny?.156:.11)
 let X=lerp(x,a,u),Y=lerp(y,b,u)
 if(!tiny)line(c,x,y,X,Y,layer[n]+'29',w*2.35)
 if(hot>0){
  c.save();c.globalAlpha*=hot*.7;c.globalCompositeOperation='lighter'
  line(c,x,y,X,Y,layer[n]+'52',w*3);line(c,x,y,X,Y,layer[n],w*1.5);c.restore()
 }
 line(c,x,y,X,Y,layer[n]+(n===0||n===5?'ff':'d2'),w)
 if(hot>0){c.save();c.globalAlpha*=hot*.94;line(c,x,y,X,Y,'#fff6ff',w*.65);c.restore()}
 return [X,Y]
}
function via(c,v,tiny,s=1){
 let [x,y]=v.pos
 circ(c,x,y,Math.max(v.size,tiny?.39:.30)/2*s,tiny?'#ffeac4':'#ffdc96')
 circ(c,x,y,v.drill/2*s,'#100d24')
}
function routes(c,g,r,tiny){
 let heads=[]
 for(let t of g.tracks){
  if(r<=t.a)break
  let u=sat((r-t.a)/(t.b-t.a)),hot=S(t.a,t.a+.004,r)*(1-S(t.b,t.b+.027,r))
  let xy=copper(c,t,u,tiny,hot)
  if(hot&&u<1)heads.push([...xy,t.layer,hot*S(1,.81,u)*S(0,.12,u)])
 }
 for(let v of g.vias)if(r>v.at){
  let u=(r-v.at)/.032
  via(c,v,tiny,S(0,.32,u))
  if(u<1){
   c.save();c.globalAlpha*=sin(Math.PI*u);circ(c,...v.pos,.14+.69*u,'#72ffef',tiny?.12:.053);c.restore()
  }
 }
 for(let [x,y,l,a] of heads){
  glow(c,sparks[l],x,y,tiny?1.68:1.42,a*.88);c.save();c.globalAlpha*=a;circ(c,x,y,tiny?.21:.128,'#fffafa');c.restore()
 }
}
function counters(g,p){
 let u=routeTime(p),mm=0,vias=0
 for(let t of g.tracks){if(u<t.a)break;mm+=t.length*sat((u-t.a)/(t.b-t.a))}
 for(let v of g.vias)if(v.at<u)vias++
 return {vias,mm}
}
const placeEnd=.285,routeEnd=.902,routeTime=p=>(p-placeEnd)/(routeEnd-placeEnd)
function fills(c,g,layerID=-1){
 for(let z of g.zones)if(layerID<0||layerID==z.layer){
  c.fillStyle=layer[z.layer]+(layerID<0?(z.layer==0?'27':z.layer==5?'13':'0e'):'64'); c.fill(z.path,'evenodd')
 }
}
function board(c,g,p,t,tiny=false){
 let u=routeTime(p),q=p/placeEnd,s=tiny?13:44,k=tiny?'lo':'hi'
 c.save();c.lineJoin='round';c.lineCap='round';c.translate(-g.x,-g.y)
 if(tiny&&p>=1){
  put(c,g,cache(g,'done',s,b=>boardAt(b,g,1.1,t,true,s,k)))
 }else boardAt(c,g,p,t,tiny,s,k)
 c.restore()
}
function boardAt(c,g,p,t,tiny,s,k){
 let u=routeTime(p),q=p/placeEnd
 put(c,g,cache(g,'base'+k,s,b=>base(b,g,tiny)))
 if(p>routeEnd){
  let f=S(routeEnd,1,p),r=40*f
  c.save()
  if(f<1){c.beginPath();c.arc(g.x-7,g.y+5,r,0,TAU);c.clip()}
  c.globalAlpha*=S(0,.5,f)
  put(c,g,cache(g,'fills'+k,s,b=>fills(b,g)))
  if(f<1){
   c.clip(g.rim);c.globalAlpha*=1-S(.65,1,f)
   circ(c,g.x-7,g.y+5,r,'#48e2ff4d',1.9);circ(c,g.x-7,g.y+5,r,'#a9fdff',.19)
  }
  c.restore()
 }
 if(u>0)routes(c,g,u,tiny)
 if(q>1.18)put(c,g,cache(g,'parts'+k,s,b=>place(b,g,2,0,tiny)))
 else place(c,g,q,t,tiny)
}
function sheet(c,g,l){
 let img=cache(g,'layer'+l,38,b=>{
  b.fillStyle='#100d23dc';b.fill(g.rim)
  fills(b,g,l)
  b.strokeStyle=layer[l];b.lineWidth=.092;b.stroke(g.rim)
  for(let t of g.tracks)if(t.layer==l)copper(b,t,1,false)
  for(let v of g.vias)via(b,v,false)
  if(l==0)place(b,g,2,0,false)
  else component(b,g.footprints.find(f=>f.ref=='J20'),false)
 })
 c.drawImage(img,-20,-20,40,40)
}
