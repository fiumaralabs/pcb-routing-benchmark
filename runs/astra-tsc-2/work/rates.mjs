import {load,elements,measures,save,padObs,point} from './rlib.mjs'
import {rf,power,getPads,dist,layers} from './board.mjs'
import {geometry} from './validate.mjs'
import {stitch} from './stitch.mjs'
const file=load(process.argv[2]||'trials/b6.json'),pours=load(process.argv[3]||'trials/b6-pour.pours.json')
const obj=file.traces.flatMap(elements),pads=padObs(file.prefix),refs=pads.filter(p=>p.net==='GND'&&['J1','J2','J10'].includes(p.ref))
const points=[]
for(const t of obj.filter(p=>rf.has(p.net)&&p.kind==='wire')){
 const n=Math.ceil(dist(t.a,t.b)*4),dx=(t.b.x-t.a.x),dy=(t.b.y-t.a.y)
 for(let i=0;i<=n;i++)points.push({x:t.a.x+dx*i/n,y:t.a.y+dy*i/n,net:t.net,dx,dy})
}
const max=ns=>Math.max(...ns),sum=ns=>ns.reduce((s,n)=>s+n,0),mean=ns=>sum(ns)/ns.length
const best=(g,v)=>Math.min(...v.map(q=>dist(g,q)))
function score({added,nearest}){
 const vias=obj.concat(added.flatMap(elements)).filter(v=>v.net==='GND'&&v.kind==='via')
 const sub=p=>['/GNSS/GNSS_ANT','/GNSS_ANT'].includes(p.net)||p.net.endsWith('GNSS_ANT')?'gnss':p.net.endsWith('LTE_ANT')?'lte':'host'
 const classes=Object.groupBy(points,sub)
 const scores=Object.values(classes).map(pp=>{
   const dc=pp.map(g=>best(g,vias))
   const dd=pp.flatMap(g=>[-1,1].map(s=>best(g,vias.filter(q=>s*((q.x-g.x)*g.dy-(q.y-g.y)*g.dx)>0))))
   return [max(dc),mean(dc),max(dd),mean(dd)]
 })
 const rate=added.length*.046+sum(scores.map(a=>a[0]*.78+a[1]*.70+a[2]*.75+a[3]*.70))+max(nearest)*1.55+mean(nearest)*1.6
 return {rate:+rate.toFixed(2),n:added.length,nearest:max(nearest).toFixed(2),qualities: scores.map(a=>a.map(v=>v.toFixed(2)).join('/')).join(' ')}
}
let results=[]
for(let pitch of [.47,.5,.53,.55,.57,.60,.635,.65,.68,.7,.725,.75,.765,.8,.83,.85,.88,.90,.925,.95,.975,1.0,1.05,1.1]){
 for(let gap of [Math.max(.78,pitch*.995),1.09,1.33]){
  const opts={pitch,gap,domains:['rf'],rf:1.55,shield:.85}
  const q=score(stitch(file,pours,opts))
  results.push({opts,...q})
 }
}
results.sort((a,b)=>a.rate-b.rate)
for(let {opts,rate,n,nearest,qualities} of results.slice(0,8))console.log(opts.pitch,opts.gap,rate,n,nearest,qualities)
save('trials/stitch-options.json',results)
