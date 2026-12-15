import {read,write,frame,parts,dist,box} from './board'
import {run} from './pack'
import {makeBoard} from './geometry'
// Use PackSolver2 for the silk legend. Fixed items come exclusively from
// the component solve. A label's network is only its packing constraint.
export function legend(src,c={}){
 const labels={}
 for(const p of src.components){
    const ref=p.ref,cc=parts[ref].court
    if(!cc)continue
    const vertical=cc.h>cc.w
    const w=Math.max(cc.w,cc.h),h=Math.min(cc.w,cc.h)
    const ht=Math.min(.57,h*.42,w/(1.04*ref.length+.6))
    const angle=Math.min(cc.w,cc.h)>1.94?0:((p.rotation+(vertical?90:0))%180)
    labels[ref]={angle,h:+ht.toFixed(3),w:+Math.min(ht,w/(1.18*ref.length+.3)).toFixed(3),stroke:+Math.min(.083,ht*.16).toFixed(3)}
 }
 const front=src.components.find(c=>c.ref==='J20')
 const tag=(id,ct,net=id)=>({componentId:id,isStatic:true,courtyard:{width:ct.w,height:ct.h,offsetFromCenter:{x:0,y:0}},center:{x:ct.x,y:ct.y},ccwRotationOffset:0,
     pads:[{padId:id+'_p',networkId:net,type:'rect',offset:{x:0,y:0},size:{x:.08,y:.08}}]})
 let fixed=src.components.filter(s=>s.ref!=='J20').map(s=>tag(s.ref,s.court))
 for(const p of front.pads.filter(q=>q.drill))fixed.push(tag('edge'+p.n,p.bb))
 if(parts.J20.silk)fixed.push(tag('mark1',parts.J20.silk))
 const links=[
    ['J1','LTE',.74],['J10','GNSS',.65],['J2','BLE',.74],['mark1','SOM-C1',.83],
    ...(c.number?[1,15,29,43].map(i=>['edge'+i,String(i),.50]):[])
 ]
 const silk=[]
 for(const [net,text,size] of links){
   const id='legend-'+net+'-'+text
   const ref=fixed.find(k=>k.componentId===net)
   const area={width:size*(text.length*1.09+.20),height:size*1.34,offsetFromCenter:{x:0,y:0}}
   const lbl={componentId:id,courtyard:area,pads:[{padId:id+'_p',networkId:net,type:'rect',offset:{x:0,y:0},size:{x:.05,y:.05}}],availableRotationDegrees:[0]}
   const input={components:[...fixed,lbl],packFirst:[id],minGap:c.gap??.085,
      bounds:{minX:frame.minX+.29,maxX:frame.maxX-.29,minY:frame.minY+.29,maxY:frame.maxY-.29},
      packPlacementStrategy:'minimum_sum_distance_to_network',packOrderStrategy:'largest_to_smallest'}
   const solver=run(input,{})
   const result=solver.packedComponents.find(p=>p.componentId===id)
   if(!result||solver.failed)continue
   const center=result.center
   const span=dist(center,ref.center)
   if(span>(size===.5?2.45:7))continue
   silk.push({type:'pcb_silkscreen_text',layer:'top',text,anchor_position:center,font_size:size,rotation:0,stroke_width:size===.5?.09:.12})
   fixed.push(tag(id,{...center,w:area.width,h:area.height}))
   console.log(text,center,span.toFixed(2))
 }
 return {...src,silk,labels}
}
if(import.meta.main){
 const [src,dest,opt='{}']=process.argv.slice(2)
 write(dest+'.json',legend(read(src),JSON.parse(opt)))
}
