import {read,write} from './board'
import {ptBox} from './clearance'
import {stats} from './geometry'
import {resume} from './recover'
export function groundDrops(src,c){
 const r=resume(src)
 const paths=[]
 const pads=r.d.names.GND.filter(p=>p.drill)
 const near=p=>Math.min(...r.traces.filter(t=>t.connection_name==='GND').flatMap(t=>t.route.filter(x=>x.route_type==='via')).concat(pads).map(v=>ptBox(v,p.bb)))
 for(const [limit,terms] of c){
   for(const name of terms.split(' ')){
     const p=r.pin(name)
     if(!p||p.net!=='GND')throw Error('ground terminal '+name)
     const old=near(p)
     if(old<=limit)continue
     const j={type:'plane',name:p.net,ids:[p.id],span:0}
     let done=false
     for(const width of [.20,.15,.1]){
       if(r.fan(p,{width,maxLength:1.04})||r.attempt(j,{width,costs:[1000,1000,-1,-1,-1,-1],anchor:'start',step:.025,maxLength:2.08,maxVias:1,range:1.22,its:8500,viaCost:5000})){
          done=true;break
       }
     }
     if(done){
       console.log('drop',name,old.toFixed(2),near(p).toFixed(2),stats([r.traces.at(-1)]).length)
       paths.push(name)
     }else console.log('bypassed',name)
   }
 }
 console.log('vias',r.out().stats.vias,'length',r.out().stats.length)
 return {...r.out(),regions:src.regions,stitchSettings:src.stitchSettings,stitches:src.stitches,returns:paths}
}
if(import.meta.main){
 const [src,dest,opt]=process.argv.slice(2)
 write(dest+'.json',groundDrops(read(src),read(opt)))
}
