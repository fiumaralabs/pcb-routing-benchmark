import fs from 'node:fs'
import {parts,getPads,rectOf,dist,mst,nets,rf,power,round} from './board.mjs'
import {caps} from './place.mjs'
import {Resvg} from '@resvg/resvg-js'
export function inspect(prefix,save=false){
 const pads=getPads(prefix),N=nets(pads),courts=prefix.slice(1).map(c=>({...rectOf(parts[c.componentId].court,c),ref:c.componentId}))
 const errors=[]
 let gap=Infinity
 for(let [i,c] of courts.entries()){
  for(let d of courts.slice(0,i)){
   const dx=Math.abs(c.x-d.x)-(c.w+d.w)/2,dy=Math.abs(c.y-d.y)-(c.h+d.h)/2
   gap=Math.min(gap,Math.max(dx,dy))
   if(Math.max(dx,dy)<-1e-5)errors.push([c.ref,d.ref,dx,dy])
  }
 }
 const scores={rf:0,cap:0,xtal:0,pwr:0,flash:0,signals:0,dec:[],rfMax:0,overlap:errors.length,gap:round(gap)}
 let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="1280" viewBox="-17 -16 34 32"><rect x="-17" y="-16" width="34" height="32" fill="#192637"/><rect x="-16.5" y="-15.5" width="33" height="31" fill="#214d46" stroke="#fff" stroke-width=".05"/>'
 for(let c of courts)svg+='<rect x="'+(c.x-c.w/2)+'" y="'+(-c.y-c.h/2)+'" width="'+c.w+'" height="'+c.h+'" fill="#11242b" stroke="#789187" stroke-width=".028" />'
 for(let p of pads) svg+='<rect x="'+(p.x-p.w/2)+'" y="'+(-p.y-p.h/2)+'" width="'+p.w+'" height="'+p.h+'" rx="'+(p.shape==='oval'?.5:p.shape==='roundrect'?p.radius:0)+'" fill="'+(rf.has(p.net)?'#fa6074':p.net==='GND'?'#557684':p.net==='VIN'?'#e26f32':power.includes(p.net)?'#bc8af4':'#d7cba7')+'" opacity="'+(p.layers[0]==='bottom'?'.3':'1')+'"/>'
 for (let [n,pp] of Object.entries(N)) {
   if(n==='GND')continue
   const cat=rf.has(n)?'rf':/HOST_X/.test(n)?'xtal':/U1_SW|HOST_DEC|HOST_DCC/.test(n)||power.includes(n)?'pwr':/FLASH/.test(n)?'flash':'signals'
   for(let {a,b,d} of mst(pp)){
    scores[cat]+=d
    if(cat==='rf')scores.rfMax=Math.max(d,scores.rfMax)
    if(cat!=='signals')svg+='<line x1="'+a.x+'" y1="'+-a.y+'" x2="'+b.x+'" y2="'+-b.y+'" stroke="'+({rf:'#fd566f',xtal:'#6efff1',pwr:'#b889eb',flash:'#f1b140'})[cat]+'" stroke-width=".04"/>'
   }
 }
 for(const [k,[ref,num]] of Object.entries(caps)){
   const a=pads.find(p=>p.ref===k&&p.number==='1'),b=pads.find(p=>p.ref===ref&&p.number===num)
   if(!a||!b)continue
   scores.cap+=dist(a,b)
   scores.dec.push(Math.min(...N[a.net].filter(p=>p.ref.startsWith('U')).map(p=>dist(a,p))))
 }
 scores.dec.sort((a,b)=>a-b)
 scores.med=scores.dec[Math.floor(scores.dec.length/2)]||0
 scores.max=scores.dec.at(-1)??0
 for(const c of courts){
   const f=Math.min(.57,c.w/(c.ref.length*.67),c.h*.61)
   svg+='<text x="'+c.x+'" y="'+(-c.y+f*.35)+'" font-size="'+f+'" fill="white" text-anchor="middle" stroke="#11242b" paint-order="stroke" stroke-width=".05" font-family="Helvetica" font-weight="bold">'+c.ref+'</text>'
 }
 svg+='</svg>'
 if(save) {
   fs.writeFileSync(save+'.svg',svg)
   fs.writeFileSync(save+'.png',new Resvg(svg).render().asPng())
   if(errors.length)console.log(errors.slice(0,8))
 }
 delete scores.dec
 return Object.fromEntries(Object.entries(scores).map(([k,v])=>[k,Math.round(v*1000)/1000]))
}
if(process.argv[1]?.endsWith('/show.mjs')){
 for(let file of process.argv.slice(2)){
  let p=JSON.parse(fs.readFileSync(file))
  console.log(file,inspect(p.prefix,file.replace('.json','')))
 }
}
