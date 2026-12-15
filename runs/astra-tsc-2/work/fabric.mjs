import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {goals,tap,buildJob,attempts,planeAttempts} from './route.mjs'
import {localGroups,populate,reservations,probe} from './plan.mjs'
import {verify,geometry} from './validate.mjs'
import {escape,paired,reach,info,clusters,paths,asPort} from './breakout.mjs'
import {dense} from './density.mjs'
import {connectPlane,localLink} from './planes.mjs'
import {objects} from './close.mjs'

const movable=p=>p.fromVia||isEdge(p)
const short=n=>n.split('/').pop()
export function policy(cfg={}){
 const signalLayers=cfg.allowed??['top','inner2','bottom']
 const lc=cfg.lc??[1000,1e6,1050,1390,1320,1040]
 const layerCosts=layers.map((l,i)=>signalLayers.includes(l)?lc[i]:1e6)
 return {layerCosts,signalLayers,viaMask:signalLayers.includes('inner4')?'inner1':'inner4'}
}
// Preserve the return-current corridor immediately below the USB pair.
export function blockers(d,opt={}){
 const o=objects(d)
 const copy=[]
 if(!opt.noShadow)for(const e of o){
  if(e.kind==='wire'&&e.net.includes('MODEM_USB_D')&&e.a.layer==='bottom')copy.push({...e,layers:['inner4'],width:e.width+.1,bbox:undefined})
 }
 return o.concat(copy)
}
export function localAccess(a,o,opts={}){
 if(movable(a))return {port:a}
 let r=dense(a,o,{vip:opts.vip,tests:[{width:.127,protect:.195,step:.025}]})
 if(!r)return
 let q=escape(a,o,{preplan:r})
 if(!q||verify(q.t,o,{viaEdge:opts.vip?0:.125,signalLayers:layers}).length)return
 return q
}
export function pairCandidates(g){
 let result=[]
 for(let i=0;i<g.length;i++){
  for(let j=i+1;j<g.length;j++){
    const ff=p=>p.some(q=>q.fromVia)?p.filter(q=>q.fromVia):p
    let list=paths(ff(g[i]),ff(g[j]))
    result.push(...list)
  }
 }
 const cost=e=>e.d+1.55*((!movable(e.a)?1:0)+(!movable(e.b)?1:0))
 return result.sort((a,b)=>cost(a)-cost(b))
}
export function trialOptions(e,opts={}){
 const both=movable(e.a)&&movable(e.b)
 const close=e.d<4.2
 const layer=policy(opts)
 const thick=/VOUT|VBUS|HOST_DEC|MODEM_IO_1V8/.test(e.net)
 const width=opts.width??(thick?.17:both?.115:.127)
 const reverse=movable(e.a)&&!movable(e.b)
 const common={...layer,width,step:opts.step??(close?.025:.05),turnCost:opts.turnCost??5800,viaCost:opts.viaCost??47000,protect:.17,reverse,reach:close?1.65:2.6,clearance:.094,maxIterations:opts.maxIterations??(close?12500:24500),hWeight:opts.hWeight??1.32}
 let tests=[
  common,
  {...common,width:thick?.127:.1,step:close?.02:.04,turnCost:4100,viaCost:42000,protect:.14,reverse:!reverse,clearance:.086,hWeight:1.41,roundMask:true,diag:.05},
  {...common,width:.1,step:.025,turnCost:3500,viaCost:30500,protect:.127,reverse,clearance:.082,hWeight:1.60,roundMask:true,diag:.04,maxIterations:opts.maxIterations??(close?17400:44100)},
  {...common,width:.1,step:.025,turnCost:4000,viaCost:37000,protect:.13,reverse:!reverse,clearance:.079,hWeight:1.52,roundMask:true,diag:.04,maxIterations:opts.maxIterations??(close?21000:56000),reach:3.6},
  {...common,width:.1,step:.02,turnCost:2800,viaCost:29500,protect:.127,reverse,clearance:.076,hWeight:1.48,roundMask:true,diag:.035,maxIterations:opts.maxIterations??95000,reach:3.1},
 ]
 if(opts.reverse)tests=tests.map(s=>({...s,reverse:!s.reverse}))
 if(opts.onlyTop)tests=tests.map(s=>({...s,onlyTop:true,viaCost:1e6}))
 return tests.slice(0,opts.depth??3)
}
export function search(e,o,opts={}){
 const tests=trialOptions(e,opts)
 const both=movable(e.a)&&movable(e.b)
 if(both||opts.direct===true){
    let t=reach(e,o,tests,opts.log)
    if(t)return [t]
    return
 }
 const forced=opts.force??false
 let t=forced?null:reach(e,o,tests.slice(0,opts.first??2),opts.log)
 let value=tt=>{let m=measures(tt);return m.len+2.35*m.nv+.128*m.turn}
 if(t&&measures([t]).nv<2&&measures([t]).len<e.d*1.35+.6)return [t]
 let trial=t?[t]:null
 if(!opts.onlyTop){
   const aa=localAccess(e.a,o,opts)
   if(aa){
    let oo=o.concat(aa.els??[])
    const bb=localAccess(e.b,oo,opts)
    if(bb){
     oo=oo.concat(bb.els??[])
     const f=paired(aa.port,bb.port)
     const u=reach(f,oo,trialOptions(f,opts),opts.log)
     if(u){
       let tt=[aa.t,bb.t,u].filter(Boolean)
       if(!trial||value(tt)<value(trial))trial=tt
     }
    }
   }
 }
 if(!trial&&!forced){
   t=reach(e,o,tests.slice(opts.first??2),opts.log)
   if(t)trial=[t]
 }
 return trial
}
export function sweep(d,opts={}){
 const tic=Date.now(),pp=getPads(d.prefix)
 const N=nets(pp),open=n=>clusters(pp,d.traces,n)
 let names=Object.keys(N).filter(n=>n&&n!=='GND'&&!power.includes(n)&&!rf.has(n)&&N[n].length>1)
 let remove=names.filter(n=>opts.remove?.includes(short(n)))
 d.traces=d.traces.filter(t=>!remove.includes(t.connection_name))
 let o=blockers(d,opts)
 names=names.filter(n=>open(n).length>1&&(!opts.only||opts.only.includes(short(n))))
 const boost=opts.priority??[]
 function priority(n){
  if(boost.includes(short(n)))return -100+boost.indexOf(short(n))
  if(/HOST_DEC|MODEM_IO_1V8/.test(n))return -60
  let c=pairCandidates(open(n))[0],p=c.d
  if(p<2.1)return -40+p
  if(/FLASH_|GNSS_HOST/.test(n))p-=opts.flash??5
  else if(/SPI|HOST_MODEM|CARRIER_I2C|GPIO/.test(n))p-=opts.host??3
  return p
 }
 names.sort((n,m)=>priority(n)-priority(m))
 let fails=[]
 for(let n of names){
   let gr=open(n)
   const start=Date.now()
   for(let i=0;gr.length>1&&i<16;i++){
    let candidate
    let pairs=pairCandidates(gr)
    for(let e of pairs.slice(0,opts.pairs??2)){
     let settings={...opts,...opts.byName?.[short(n)]}
     candidate=search(e,o,settings)
     if(candidate)break
    }
    if(!candidate){fails.push(n);console.log('FAIL',short(n),Date.now()-start);break}
    for(let t of candidate){o.push(...elements(t));d.traces.push(t)}
    if(opts.verbose){let m=measures(candidate);console.log('ok',short(n),m.len.toFixed(2),m.nv,m.turn,Date.now()-start)}
    const count=gr.length
    gr=open(n)
    if(gr.length>=count)throw Error('cluster problem '+n)
   }
 }
 console.log('pass',names.length-fails.length,'failed',fails.length,'time',((Date.now()-tic)/1000).toFixed(1))
 info(d)
 return d
}
if(process.argv[1]?.endsWith('/fabric.mjs')){
 const file=load(process.argv[2]||'trials/seed2.json')
 const result=sweep(file,JSON.parse(process.argv[4]||'{}'))
 save(process.argv[3]||'trials/b1.json',result)
}
