import {load,elements,measures,solveEdge,point,save,isEdge} from './rlib.mjs';import {getPads,nets,dist,layers,rf,power} from './board.mjs'
import {objects} from './close.mjs';import {verify,geometry} from './validate.mjs';import {clusters,paired,reach,info,asPort} from './breakout.mjs'
import {blockers,pairCandidates,trialOptions,localAccess,sweep} from './fabric.mjs'
import {scan,netScores} from './score.mjs'
const short=n=>n.split('/').pop()
export function value(tt,opts={}){
 let m=scan(tt),els=tt.flatMap(elements).filter(s=>s.kind==='wire')
 let extra=0
 for(let s of els){
  let distPenalty=s.a.layer==='inner3'?.07:s.a.layer==='inner4'?.085:0
  let widthPenalty=Math.max(0,.127-s.width)*2.1
  extra+=dist(s.a,s.b)*(distPenalty+widthPenalty)
 }
 return m.len+extra+(opts.vpen??3.7)*m.nv+.208*m.corner+1*m.right+3*m.acute+.10*m.tiny
}
export function bothUsed(ts,n){
 let wires=ts.filter(t=>t.connection_name===n).flatMap(elements).filter(p=>p.kind==='wire')
 let vias=ts.filter(t=>t.connection_name===n).flatMap(elements).filter(p=>p.kind==='via')
 return vias.every(v=>new Set(wires.filter(w=>geometry(w,v)<.12).map(w=>w.a.layer)).size>=2)
}
export function options(t,e,opts={}){
 let w=t.route.find(p=>p.route_type==='wire').width,ww=Math.max(.10,Math.min(w,.115))
 let old=scan([t])
 const routable=['top','bottom','inner2','inner3','inner4']
 const long=e.d>9
 const settings={width:w,signalLayers:routable,layerCosts:[1000,1e6,1000,1080,1100,1000],viaMask:'inner1',step:long?.05:.04,turnCost:9700,viaCost:92000,protect:.14,reach:2.6,clearance:.092,hWeight:1.25,maxIterations:opts.iter??(long?28000:18000)}
 let first={...settings,reverse:true,margin:0,turnCost:7300,step:long?.04:.025,clearance:.087}
 let great={...settings,layerCosts:[1000,1e6,1000,1000,1000,1000],reverse:true,width:ww,step:.05,turnCost:9600,clearance:.082,hWeight:1.38,diag:.05}
 let other={...settings,reverse:false,step:.025,width:ww,turnCost:6400,clearance:.08,hWeight:1.42,diag:.055,maxIterations:opts.iter??42000}
 let finish={...other,layerCosts:[1000,1e6,1000,1000,1000,1000],reverse:true,width:.1,step:.025,turnCost:6500,clearance:.079,roundMask:true}
 if(opts.alt)return [finish,{...other,turnCost:4400,hWeight:1.12,step:.04},{...great,width:.1,step:.04,reverse:false},{...other,reverse:true,step:.02,width:.1,viaCost:78000,turnCost:4200},{...settings,hWeight:1.075,step:.05,diag:.045}]
 return [settings,great,first,other,finish]
}
export function improve(d,opts={}){
 let orig=netScores(d),pp=getPads(d.prefix)
 const ranks=orig.scores.map(s=>s.n)
 let total=0,time=Date.now()
 const jobs=d.traces.filter(t=>{
  const n=t.connection_name
  if(!n||power.includes(n)||rf.has(n)||n==='GND'||/MODEM_USB_D|HOST_DEC|HOST_X|RESERVED_LINK|U1_SW|HOST_DCC|MODEM_IO_1V8|VOUT|VBUS/.test(n)||t.fanout||!t.link.includes(' ~ '))return false
  if(opts.only&&!opts.only.includes(short(n)))return false
  let m=scan([t])
  return m.len>1.3&&(m.corner>=(opts.min??5)||m.nv>=2)
 }).sort((a,b)=>ranks.indexOf(a.connection_name)-ranks.indexOf(b.connection_name))
 for(let [i,t] of jobs.entries()){
  let idx=d.traces.indexOf(t),n=t.connection_name
  const rest=d.traces.filter(u=>t!==u)
  let points=pp.concat(rest.filter(u=>u.connection_name===n).flatMap(elements).filter(p=>p.kind==='via').map(q=>asPort(q,n)))
  let [a,b]=t.link.split(' ~ ').map(id=>points.find(p=>p.id===id))
  if(!a||!b)continue
  let e=paired(a,b)
  const o=blockers({...d,traces:rest})
  const start=Date.now()
  let winner={t,cost:value([t])}
  let old=measures([t])
  for(let s of options(t,e,opts).slice(0,opts.depth??5)){
    let u=reach(e,o,[s])
    if(u){
     let cost=value([u])
     const m=measures([u])
     if(cost<winner.cost-.065&&m.nv<=old.nv&&bothUsed(rest.concat(u),n)&&clusters(pp,d.traces.map(x=>x===t?u:x),n).length===1){
      winner={t:u,cost}
      if(m.nv===0&&m.turn<2)break
     }
    }
    if(Date.now()-start>(opts.budget??1450))break
  }
  if(winner.t!==t){
   d.traces[idx]=winner.t
   total++
   const next=measures([winner.t])
   console.log('better',short(n),'saved',+(old.len-next.len).toFixed(2),old.nv-next.nv,old.turn-next.turn)
  }
  if((i+1)%10===0)console.log('ran',i+1,'of',jobs.length,'improved',total,'sec',Math.round((Date.now()-time)/1000))
 }
 console.log('improved',total,'of',jobs.length,'sec',Math.round((Date.now()-time)/1000))
 info(d)
 return d
}
if(process.argv[1]?.endsWith('/smooth.mjs')){
 const file=load(process.argv[2]||'trials/rf2.json')
 const result=improve(file,JSON.parse(process.argv[4]||'{}'))
 save(process.argv[3]||'trials/m1.json',result)
}
