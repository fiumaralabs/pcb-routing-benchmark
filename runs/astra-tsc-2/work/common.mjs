import {load,elements,measures,solveEdge,point,save,isEdge} from './rlib.mjs';import {getPads,nets,dist,layers,rf,power} from './board.mjs'
import {objects} from './close.mjs';import {verify,geometry} from './validate.mjs';import {clusters,paired,reach,info,asPort,escape} from './breakout.mjs'
import {blockers,pairCandidates,trialOptions,localAccess,sweep} from './fabric.mjs'
import {supply} from './setup.mjs';import {dense} from './density.mjs';import {attempts,goals,tap} from './route.mjs'
let d=load(process.argv[2]||'trials/m3.json')
let pp=getPads(d.prefix)
const initial=d.traces.slice()
const closest=(a,b)=>{if(b.w<3||b.h<3)return b
 const into=(k,p)=>b[k]+Math.min(b[p]/2-.25,Math.max(-b[p]/2+.25,a[k]-b[k]))
 return {...b,x:into('x','w'),y:into('y','h')}
}
for(let [idx,t] of d.traces.entries()){
 const n=t.connection_name,[i,j]=t.link.split(' ~ ')
 const a=pp.find(p=>p.id===i),b=pp.find(p=>p.id===j)
 const rest=d.traces.filter(t1=>t1!==t)
 const o=blockers({...d,traces:rest}),same=o.filter(s=>s.net===n&&s.kind==='wire')
 let replacement
 if(n==='GND'&&a&&b&&(Math.min(a.w,a.h)>3||Math.min(b.w,b.h)>3)){
  const e=paired(closest(b,a),closest(a,b))
  replacement=reach(e,o,[{step:.025,width:.20,onlyTop:true,viaCost:1e6,reach:.5,maxIterations:5000}])
 }else if(power.includes(n)&&j?.startsWith('inner')&&a){
  const v=elements(t).find(e=>e.kind==='via')
  if(v&&initial.filter(u=>u!==t&&u.connection_name===n).flatMap(elements).some(s=>s.kind==='wire'&&s.a.layer==='top'&&geometry(s,v)<.00001)&&same.some(s=>s.a.layer==='top'&&geometry(s,v)<.00001)){
   // Already routed trace is the plane terminal. Let KRT solve just the layer change.
   const end={...a,x:v.x,y:v.y}
   const e=tap(end,j)
   const tests=[.025,.02,.0125,.01].map(step=>({...t.settings,step,signalLayers:['top',j],maxIterations:3800}))
   let u=reach(e,o,tests)
   if(u&&measures([u]).len===0&&measures([u]).nv===1)replacement=u
  }
 }else if(n.endsWith('SIM1_CLK')&&a&&!a.drill&&j?.startsWith('land')){
  let target=pp.find(p=>p.net===n&&p.ref.startsWith('C'))
  if(target)replacement=reach(paired(a,target),o,[{step:.025,width:.127,onlyTop:true,viaCost:1e6,reach:.6}])
 }else if(power.includes(n)&&a&&b){
  const contacts=o.filter(s=>s.kind==='via'&&s.net===n).map(v=>asPort(v,n))
  const seg=elements(t)
  const touches=contacts.filter(p=>seg.some(s=>s.kind==='wire'&&same.some(q=>geometry(q,s)===0&&geometry(q,{...p,kind:'via'})===0)))
  if(touches.length&&!touches.some(p=>seg.some(s=>s.kind==='wire'&&geometry(s,{...p,kind:'via'})<.001))&&t.route.some(p=>p.route_type==='wire')&&measures([t]).nv===0){
   const picks=touches.flatMap(v=>[a,b].map((p,i)=>({v,p,other:i?a:b}))).filter(({v,p})=>dist(v,p)<.65).sort((a,b)=>dist(a.p,a.v)-dist(b.p,b.v))
   for(let {v,p,other} of picks){
    if(!seg.some(s=>s.kind==='wire'&&geometry(s,{...v,kind:'via'})<.30))continue
    if(!rest.some(u=>u.link.startsWith(p.id+' ~ inner')&&elements(u).filter(s=>s.kind==='via').some(q=>dist(q,v)<.001)))continue
    let x=reach(paired(other,v),o,[{step:.025,width:t.route[0].width,onlyTop:true,viaCost:1e6,reach:.7,hWeight:1.04,turnCost:5500}])
    if(x&&measures([x]).len<measures([t]).len-.08){replacement=x;break}
   }
  }
 }
 if(replacement){console.log('KRT',t.link,replacement.link,measures([t]).len,measures([replacement]).len);d.traces[idx]=replacement}
}
info(d)
save(process.argv[3]||'trials/m4.json',d)
