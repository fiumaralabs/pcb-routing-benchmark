import {Router,PL,jobPair,netPairs,defaultCosts,terminal} from './router'
import {read,write,isRF,pwr,dist,short,layers} from './board'
import {stats,point} from './geometry'
import {regionsForPour} from './pour'
import {supply,powerJobs,configs,fmt} from './solve'
import {plane} from './sequence'
import {verify} from './clearance'
export function resume(src,c={}){
  const original=src.components.map(c=>({componentId:c.ref,center:c.center,ccwRotationOffset:c.rotation,pads:[]}))
  let r=new Router({pack:original},{...src.config,cross:.025,reserve:false,reuse:false,obstacleStep:.075,...c})
  for(const t of src.traces)r.retain(t,t.sourceJob,t)
  r.events=[...src.events]
  return r
}
function pairOptions(n,opt={}){
 const width=opt.width??(n==='GND'?.19:pwr(n)?.2:.127)
 const costs=[1150,-1,1250,1060,-1,1000]
 const base={open:true,step:.025,width,h:1.55,rfMargin:.04,viaCost:28000,turnCost:2500,its:50000}
 const narrow={...base,width:.1,rfMargin:0,tight:true,h:1.65,viaCost:16000,turnCost:1500,costs,anchor:true}
 const via={...narrow,allowViaInPad:true}
 return [
   {...base,step:.05,its:21000},
   {...base,anchor:true},
   narrow,
   {...narrow,step:.02,flip:true},
   via,
   {...via,flip:true},
   {...via,step:.02},
   {...via,h:1.3,clearance:.085,tight:false,flip:true},
   {...via,clearance:.08},
   {...via,clearance:.08,flip:true},
   {...via,step:.0125,its:140000},
 ]
}
function sites(r,g){
 const out=[]
 for(const id of g.ids){
   const p=r.d.index[id]
   out.push({id,p:terminal(p),layers:p.drill?['bottom','top','inner3','inner2']:p.layers})
 }
 for(const v of g.via){
    const p={x:v[0],y:v[1]}
    out.push({id:g.ids[0],p,layers:['bottom','inner3','inner2','top'],via:true})
 }
 return out
}
export function bridge(r,n,g,h,opts={}){
  const from=sites(r,g),to=sites(r,h)
  const pairs=[]
  for(const a of from)for(const b of to){
     const length=dist(a.p,b.p)
     if(length>(opts.limit??50))continue
     const cost=length+(a.via?-.8:0)+(b.via?-.8:0)
     pairs.push({a,b,length,cost})
  }
  pairs.sort((a,b)=>a.cost-b.cost)
  for(const {a,b,length} of pairs.slice(0,opts.pairs??6)){
     const ids=[a.id,b.id].filter(Boolean)
     const j={name:n,type:'islands',ids,span:length}
     const ls=[]
     for(const l of a.layers)for(const m of b.layers)ls.push([l,m])
     ls.sort((v,w)=>(v[0]!==v[1])-(w[0]!==w[1]))
     for(const k of pairOptions(n,opts).slice(0,opts.tries??20)){
       if(k.allowViaInPad&&opts.off)break
       for(const [l,m] of ls.slice(0,opts.layers??5)){
          const branch=[point(a.p,l),point(b.p,m)]
          const cfg={...k,branch,top:l===m&&l==='top'&&!k.allowViaInPad&&length<5}
          if(cfg.flip)cfg.branch=branch.reverse()
          if(opts.keepPlane&&l===m)cfg.costs=layers.map(layer=>layer===l?1000:-1)
          if(opts.maxLength)cfg.maxLength=opts.maxLength
          if(opts.maxVias!=null)cfg.maxVias=opts.maxVias
          const t=r.attempt(j,cfg)
          if(t)return t
       }
     }
  }
  return null
}
export function supplyGroups(r,n,group,all,c={}){
 const planes=group.ids.map(id=>r.d.index[id]).sort((a,b)=>Number(a.ref.startsWith('J'))-Number(b.ref.startsWith('J')))
 const ground=n==='GND'
 for(const p of planes){
   if(p.ref.startsWith('J')) continue
   if(ground){
     for(const width of [.2,.13,.1])if(r.fan(p,{width,maxLength:1.4}))return true
   }else if(!group.via.length&&supply(r,p))return true
 }
 if(ground||!group.via.length){
   for(const p of planes){
     if(p.ref.startsWith('J')) continue
     const j={type:'plane',ids:[p.id],name:n,span:0}
     for(const width of [.18,.12,.1]){
       let costs=layers.map(l=>l==='top'||l===PL[n]?1000:-1)
       if(r.attempt(j,{width,costs,step:.025,anchor:'start',viaCost:7500,range:1.45,maxLength:3,maxVias:1,its:20000}))return true
     }
   }
 }
 const b=bridge(r,n,group,all[0],{limit:ground?3.5:15,maxLength:ground?4:20,tries:3,pairs:4,layers:2,maxVias:0})
 if(b)return true
 if(!group.via.length&&!c.off&&!(ground&&c.deferGroundVias))for(const p of planes){
    if(p.ref.startsWith('J'))continue
    for(const step of [.025,.02]){
      if(r.attempt({type:'plane',ids:[p.id],name:n,span:0},{width:.15,costs:layers.map(l=>l==='top'||l===PL[n]?1000:-1),allowViaInPad:true,step,tight:true,anchor:'start',maxVias:1,its:9000}))return true
    }
 }
 return false
}
export function recover(src,groups,c={}){
 const r=resume(src,c)
 const remaining=[]
 for(const [n,gs] of Object.entries(groups).sort(([a],[b])=>Number(a==='GND')-Number(b==='GND'))){
    if(gs.length<2||c.skipGround&&n==='GND')continue
    for(const g of gs.slice(1)){
       const t=performance.now()
       const ok=PL[n]?supplyGroups(r,n,g,gs,c):bridge(r,n,g,gs[0],c)
       console.log(ok?'OK':'FAIL',short(n),g.ids.map(s=>s.split('#')[0]).join(),Math.round(performance.now()-t),ok?stats([r.traces.at(-1)]).length:r.errors.at(-1)?.error?.slice(0,65))
       if(!ok)remaining.push({name:n,ids:g.ids})
    }
 }
 return {output:{...r.out(),remaining,regions:regionsForPour},r}
}
if(import.meta.main){
 const [src,groupPath,dest,opts='{}']=process.argv.slice(2)
 const {output,r}=recover(read(src),read(groupPath),JSON.parse(opts))
 write(dest+'.json',output)
 write(dest+'-errors.json',r.errors)
}
