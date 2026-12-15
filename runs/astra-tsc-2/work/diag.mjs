import {getPads,dist,layers,rf,power} from './board.mjs'
import {load,elements,measures,padObs,point} from './rlib.mjs'
import {geometry} from './validate.mjs'
import {probe} from './plan.mjs'
import {info,linkVia,reach,paired,escape,span} from './breakout.mjs'
const d=load(process.argv[2]||'trials/more.json'),obj=padObs(d.prefix),o=obj.concat(d.traces.flatMap(elements)),pp=getPads(d.prefix)
info(d)
for(let p of pp.filter(p=>process.argv.slice(3).includes(point(p)))){
 const v={kind:'via',...p},r=probe(p,o,{layer:p.net==='GND'?'inner1':'inner3'}),copper=o.slice(obj.length).filter(q=>geometry(q,v)<1).map(q=>(q.net||'').split('/').pop()+'@'+geometry(q,v).toFixed(2)+'/'+(q.kind==='via'?'v':q.a.layer))
 console.log(point(p),p.net,p.x,p.y,p.w,p.h,r?[r.dist.toFixed(2),r.vip,r.v.x,r.v.y]:'fail',copper.join(' '))
}
for(let t of d.traces){
 let ww=elements(t).filter(s=>s.kind==='wire')
 if(!(ww.some(w=>w.a.layer==='inner3')||power.includes(t.connection_name)||t.connection_name.includes('USB_D')||process.argv.slice(3).some(id=>t.link.includes(id+':'))))continue
 console.log(t.connection_name.split('/').pop(),t.link,ww[0]?.width,measures([t]).len,measures([t]).nv,[...new Set(ww.map(w=>w.a.layer))].join(' '))
}
