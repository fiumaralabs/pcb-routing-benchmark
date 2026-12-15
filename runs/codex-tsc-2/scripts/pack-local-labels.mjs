import fs from 'node:fs';
import {PackSolver2} from 'calculate-packing';
const label=process.argv[2];
const parts=JSON.parse(fs.readFileSync('input-geometry.json'));
const placement=JSON.parse(fs.readFileSync(`attempts/${label}/placement.json`));
const texts=JSON.parse(fs.readFileSync('label-geometry.json'));
const rectangles=placement.map(p=>{const f=parts.find(f=>f.ref===p.componentId),a=(p.ccwRotationDegrees??p.ccwRotationOffset)*Math.PI/180,c=f.courtyard;return {id:f.ref,x:p.center.x+c.offsetFromCenter.x*Math.cos(a)-c.offsetFromCenter.y*Math.sin(a),y:p.center.y+c.offsetFromCenter.x*Math.sin(a)+c.offsetFromCenter.y*Math.cos(a),w:Math.abs(c.width*Math.cos(a))+Math.abs(c.height*Math.sin(a)),h:Math.abs(c.width*Math.sin(a))+Math.abs(c.height*Math.cos(a))};});
const bodyRects=[...rectangles];
if(process.env.PAD_LABELS){rectangles.length=0;for(const p of placement){const f=parts.find(f=>f.ref===p.componentId),a=(p.ccwRotationDegrees??p.ccwRotationOffset)*Math.PI/180;for(const q of f.pads.filter(q=>q.layers.includes('F.Cu'))){const cb=q.shape===6?q.copper_bbox:null,off=cb?.offsetFromCenter??q.offset,x=p.center.x+off.x*Math.cos(a)-off.y*Math.sin(a),y=p.center.y+off.x*Math.sin(a)+off.y*Math.cos(a),r=cb?a:(a+q.rotation*Math.PI/180),w=cb?.width??q.size.x,h=cb?.height??q.size.y;rectangles.push({id:q.id,x,y,w:Math.abs(w*Math.cos(r))+Math.abs(h*Math.sin(r))+.3,h:Math.abs(w*Math.sin(r))+Math.abs(h*Math.cos(r))+.3});}const b=bodyRects.find(b=>b.id===p.componentId);rectangles.push({...b,w:.01,h:.01});}}
if(process.env.EXTRA_LABEL_OBSTACLES)rectangles.push(...JSON.parse(fs.readFileSync(process.env.EXTRA_LABEL_OBSTACLES)).filter(r=>!process.env.DROP_OLD_LABEL_OBSTACLES||!r.ref));if(process.env.BLOCK_BODIES)rectangles.push(...bodyRects.filter(r=>/^[UJYL]/.test(r.id)).map(r=>({...r,id:'body_'+r.id})));const result=[];
for(const t of [...texts].filter(t=>t.ref!=='J20').sort((a,b)=>(process.env.LABEL_PRIORITY?(Number(new RegExp(process.env.LABEL_PRIORITY).test(b.ref))-Number(new RegExp(process.env.LABEL_PRIORITY).test(a.ref))):0)||a.width-b.width)){
 const body=bodyRects.find(r=>r.id===t.ref),reach=Number(process.env.LABEL_REACH??1.8);
 const bounds={minX:Math.max(-15,body.x-body.w/2-reach),maxX:Math.min(15,body.x+body.w/2+reach),minY:Math.max(-14,body.y-body.h/2-reach),maxY:Math.min(14,body.y+body.h/2+reach)};
 const fixed=rectangles.filter(r=>r.ref!==t.ref).map(r=>{const x1=Math.max(bounds.minX,r.x-r.w/2),x2=Math.min(bounds.maxX,r.x+r.w/2),y1=Math.max(bounds.minY,r.y-r.h/2),y2=Math.min(bounds.maxY,r.y+r.h/2);return x2>x1&&y2>y1?{componentId:'fixed_'+r.id,isStatic:true,center:{x:(x1+x2)/2,y:(y1+y2)/2},ccwRotationOffset:0,courtyard:{offsetFromCenter:{x:0,y:0},width:x2-x1,height:y2-y1},pads:[{padId:'anchor_'+r.id,networkId:r.id===t.ref?t.ref:'fixed_'+r.id,type:'rect',offset:{x:0,y:0},size:{x:.01,y:.01}}]}:null}).filter(Boolean);
 const dynamic={componentId:t.ref,courtyard:{offsetFromCenter:{x:0,y:0},width:t.width+.05,height:t.height+.05},pads:[{padId:'text_'+t.ref,networkId:t.ref,type:'rect',offset:{x:0,y:0},size:{x:.01,y:.01}}],availableRotationDegrees:[0,90]};
 const input={components:[...fixed,dynamic],bounds,minGap:.05,packOrderStrategy:'largest_to_smallest',packPlacementStrategy:'minimum_sum_squared_distance_to_network',disconnectedPackDirection:'nearest_to_center'};
 const s=new PackSolver2(input);s.solve();const p=s.packedComponents.find(p=>!p.isStatic);
 if(!p){console.log(t.ref,s.solved,s.failed,s.error);continue;}
 result.push({...p,...t});const oldIndex=rectangles.findIndex(r=>r.ref===t.ref);if(oldIndex>=0)rectangles.splice(oldIndex,1);const swap=p.ccwRotationOffset%180!==0;rectangles.push({id:'label_'+t.ref,x:p.center.x,y:p.center.y,w:swap?t.height+.1:t.width+.1,h:swap?t.width+.1:t.height+.1});
}
fs.writeFileSync(`attempts/${label}/${process.env.LABEL_OUTPUT??(process.env.PAD_LABELS?'labels-pads':'labels-local')}.json`,JSON.stringify(result));console.log('Placed nearby labels',result.length);
