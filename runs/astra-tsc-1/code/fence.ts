import {read,write,layers,isRF,dist,frame} from './board'
import {solvePour,regionsForPour} from './pour'
import {stitch} from './stitch'
import {resume} from './recover'
import {ptBox} from './clearance'
// Define via-stitching regions from package and pad envelopes. Overlapping
// pour regions are combined by the copper-pour and stitching solvers.
function bounds(b,m){
  return {minX:Math.max(frame.minX+.26,b.x-b.w/2-m),maxX:Math.min(frame.maxX-.26,b.x+b.w/2+m),
    minY:Math.max(frame.minY+.26,b.y-b.h/2-m),maxY:Math.min(frame.maxY-.26,b.y+b.h/2+m)}
}
export const areas={
   rf:{refs:'J1 J2 J10 L4 L5 L6',margin:.99},
   ep:{pins:'U5.49 U8.9',margin:-.12,thermal:true},
   thermal:{refs:'U3',margin:-.7},
   power:{refs:'U1 C8 C9 C1 C2 C3 C4 C5 C6 C7 C43 C30 C80 C81',margin:.8}
}
async function masks(src,r,c){
   const region=src.regions.find(a=>a.layer==='inner1')
   const ps=c.pins?c.pins.split(' ').map(p=>r.pin(p).bb):c.refs.split(' ').map(id=>r.d.components.find(c=>c.ref===id).court)
   const regions=ps.map(b=>({...region,bounds:bounds(b,c.margin),board_edge_margin:0}))
   const x=await solvePour({...src,regions})
   return x.brep_shapes_by_region.flat()
}
async function trial(src,r,top,a,region,config){
 const lower=await masks(src,r,region)
 const found=[]
 for(const pitch of config.pitch){
   let jobs
   try{jobs=stitch(r,[top,lower],{pitch,edge:config.edge??0,sep:config.sep??1,thermal:region.thermal})}
   catch(e){if(config.verbose)console.log('reject',a,pitch,e.message.slice(0,60));continue}
   const d=jobs.map(u=>u.via)
   const focus=a==='rf'?r.d.pads.filter(p=>/^(J1|J2|J10)$/.test(p.ref)&&p.net==='GND').map(p=>p.bb):
     a==='ep'?region.pins.split(' ').map(id=>r.pin(id).bb):[]
   const gaps=focus.map(bb=>Math.min(10,...d.map(v=>ptBox(v,bb))))
   const hit=focus.map(bb=>d.filter(v=>ptBox(v,bb)<.92).length)
   const price=jobs.length*(config.weight??.12)+gaps.reduce((s,n)=>s+n**2,0)+hit.reduce((s,n)=>s+Math.max(0,(a==='rf'?1:2)-n)*1,0)
   if(config.verbose)console.log(a,pitch,d.length,price.toFixed(2),gaps.map(x=>x.toFixed(2)).join(),hit.join())
   if(d.length)found.push({jobs,pitch,price,hit,gaps})
 }
 found.sort((a,b)=>a.price-b.price)
 if(!found.length)throw Error('no stitching solution '+a)
 const {jobs,pitch,price,hit,gaps}=found[0]
 for(const {t,j,info} of jobs)r.retain(t,{...j,region:a},info)
 console.log('stitch',a,pitch,jobs.length,hit.join(),gaps.map(n=>n.toFixed(2)).join())
 return {a,pitch,price,hit,gaps,vias:jobs.map(j=>j.via)}
}
export async function go(src,c){
  const r=resume(src)
  const base=(await solvePour(src)).brep_shapes_by_region
  const steps=[]
  for(const [a,config] of Object.entries(c)){
    const region={...areas[a],...config.region}
    const record=await trial(src,r,base[0],a,region,config)
    steps.push(record)
  }
  console.log('total vias',r.out().stats.vias)
  return {...r.out(),regions:src.regions,stitchSettings:c,stitches:steps}
}
if(import.meta.main){
 const [src,dest,opt]=process.argv.slice(2)
 const solution=await go(read(src),opt.startsWith('{')?JSON.parse(opt):read(opt))
 write(dest+'.json',solution)
}
