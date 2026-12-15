import {frame,layers} from './board'
import {PL} from './router'
import {traceObs,rect,padObs,point} from './geometry'
export const regionsForPour=layers.map(layer=>{
 const net=Object.keys(PL).find(k=>PL[k]===layer)??'GND'
 // Board-edge and net-class rules also apply at KiCad refill.
 const margin=layer==='top'?.11:.13
 return {shape:'rect',layer,bounds:frame,connectivityKey:net,padMargin:margin,traceMargin:margin,
  board_edge_margin:.25,use_thermal_reliefs:false,minThickness:.10}
})
export async function solvePour(b){
 const {initializeManifoldGeometry,CopperPourPipelineSolver}=await import('@tscircuit/copper-pour-solver')
 await initializeManifoldGeometry()
 const pads=[]
 const cpads=b.components.flatMap(c=>c.pads.filter(p=>p.layers.length))
 function add(layer,net,spec){pads.push({padId:'p'+pads.length,layer,connectivityKey:net,...spec})}
 for(const p of cpads)for(const layer of p.layers){
   const {w,h,x,y}=p.bb
   const base={x,y,width:w,height:h,ccwRotation:0}
   const shape=p.shape==='circle'?{shape:'circle',x,y,radius:w/2}:
     p.shape==='oval'?{shape:'oval',...base}:
     p.shape==='roundrect'?{shape:'pill',...base,radius:p.rr}:
     {shape:'rect',bounds:{minX:x-w/2,maxX:x+w/2,minY:y-h/2,maxY:y+h/2}}
   add(layer,p.net,{...shape,isSmtPad:!p.drill,isPlatedHole:!!p.drill})
 }
 for(const c of b.components)for(const poly of c.keepouts)add('top','keepout',{shape:'polygon',points:poly})
 for(const t of b.traces){
    let prev=null
    for(const p of t.route){
       if(p.route_type==='via'){
          for(const layer of layers)add(layer,t.connection_name,{shape:'circle',x:p.x,y:p.y,radius:t.viaDiameter/2})
          prev=null
       }else{
          if(prev)add(p.layer,t.connection_name,{shape:'trace',width:p.width,segments:[{x:prev.x,y:prev.y},{x:p.x,y:p.y}]})
          prev=p
       }
    }
 }
 const solver=new CopperPourPipelineSolver({regionsForPour:b.regions,pads})
 solver.solve()
 if(solver.failed)throw Error(solver.error)
 return solver.getOutput()
}
