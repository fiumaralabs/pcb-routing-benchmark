import {load,elements,measures,solveEdge,point,save,isEdge} from './rlib.mjs';import {getPads,nets,dist,layers,rf,power} from './board.mjs'
import {objects} from './close.mjs';import {verify,geometry} from './validate.mjs';import {clusters,paired,reach,info,asPort,escape} from './breakout.mjs'
import {blockers,pairCandidates,trialOptions,localAccess,sweep} from './fabric.mjs'
import {supply} from './setup.mjs';import {dense} from './density.mjs';import {attempts,goals} from './route.mjs'
let original=load(process.argv[2]||'trials/m2.json')
let pp=getPads(original.prefix),N=nets(pp),u33=pp.find(p=>point(p)==='U5.33'),u32=pp.find(p=>point(p)==='U5.32')
const temp=original.traces.find(t=>t.link.startsWith(u33.id))
const target=elements(temp).find(v=>v.kind==='via'),end=asPort(target,u33.net)
const omit=t=>(t.connection_name.endsWith('HOST_DECA')&&(t===temp||t.link.includes(end.id)||t.link.startsWith('C36.')))||t.connection_name.includes('HOST_XC')
const seed=original.traces.filter(t=>!omit(t))
let best
for(let guard of [.18,.16,.135,.27,.31,.38,.43]){
 const d={...original,traces:seed.slice()}
 let o=blockers(d)
 let add=t=>{o.push(...elements(t));d.traces.push(t)}
 let v=dense(u32,o,{layer:'inner1',tests:[{step:.02,protect:guard,clearance:.085,diag:.03,roundMask:true}]})
 if(!v)continue
 let t=supply(u32,o,{preplan:v,width:.18})
 if(!t)continue
 add(t)
 let r=dense(u33,o,{tests:[{step:.025,protect:.14,clearance:.08,diag:.03,roundMask:true}]})
 if(!r)continue
 let q=escape(u33,o,{preplan:r})
 if(!q)continue
 add(q.t)
 for(let e of goals(d.prefix).filter(e=>e.net.includes('HOST_XC'))){
   let tests=attempts(e).slice(0,4).concat([.025,.02,.0125,.01].flatMap(step=>[true,false].map(reverse=>({reverse,step,width:.1,viaCost:1e6,onlyTop:true,turnCost:4000,clearance:.082,diag:.034,reach:1.55,maxIterations:11000}))))
   let u=reach(e,o,tests)
   if(u)add(u)
 }
 let c=d.traces.filter(t=>t.connection_name.includes('HOST_XC'))
 console.log(guard,v.v.x,v.v.y,q.port.x,q.port.y,c.length,measures(c))
 if(c.length<2)continue
 if(!best||measures(c).len<best.len)best={len:measures(c).len,d}
 if(best.len<6.35)break
}
if(best){
 const d=best.d
 sweep(d,{only:['HOST_DECA'],width:.17,depth:4,verbose:true,allowed:['top','inner2','bottom']})
 save(process.argv[3]||'trials/m3.json',d)
}
