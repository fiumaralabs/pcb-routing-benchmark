import {verify,traceFeatures,padFeatures} from './clearance'
// SimpleRouteJson adapter for the installed tscircuit local routers.
// The WASM router is opaque. We retain or reject whole solver outputs only.
import {KiCadRoutingToolsAutorouter as KRT} from "@tscircuit/krt-wasm"
import {FanoutSolver} from "@tscircuit/fanout-solver"
import {read,write,frame,layers,design,board,pwr,dist,rnd,isRF,short} from "./board"
import {makeBoard,point,rect,stats,within,traceObs} from "./geometry"
export const PL={GND:'inner1',VIN:'inner2',VDD_HOST_1V8:'inner3'}
const forbidden=-1
export const defaultCosts=[1000,forbidden,1340,1130,forbidden,1030]
const rectBox=(ps,pad,edge)=>{
 const xs=ps.map(p=>p.x),ys=ps.map(p=>p.y)
 return {
   minX:Math.max(frame.minX+edge,Math.min(...xs)-pad),maxX:Math.min(frame.maxX-edge,Math.max(...xs)+pad),
   minY:Math.max(frame.minY+edge,Math.min(...ys)-pad),maxY:Math.min(frame.maxY-edge,Math.max(...ys)+pad)}
}
const len=t=>stats([t]).length
const key=p=>p.id.split('#')[0]
const stretch=(o,r)=>r?{...o,width:o.width+2*r,height:o.height+2*r}:o
export function terminal(p,opt={}){
  const pt={...point(p, opt.layer??p.layer??p.layers[0]),pointId:p.id,pcb_port_id:p.id}
  if(p.drill){
    // For a half-hole the routable port is the middle of the inboard land.
    const inset=(1+p.drill/2)/2
    for(const axis of ['x','y'])if(Math.abs(p[axis])>=frame['max'+axis.toUpperCase()]-.001)pt[axis]-=Math.sign(p[axis])*inset
    if(opt.multi){delete pt.layer;pt.layers=['top','bottom','inner3','inner2']}
  }
  return pt
}
function keepoutForVias(o,n){
  return {...o,layers:[n==='GND'?'inner4':'inner1'],connectedTo:[]}
}
export const jobPair=(p,q,opts={})=>{
 if(p.net!==q.net)throw Error('mixed nets')
 if(p.drill&&!q.drill)[p,q]=[q,p]
 return {type:'pair',name:p.net,ids:[p.id,q.id],span:dist(terminal(p),terminal(q)),...opts}
}
export function netPairs(list){
 const tree=[...list].sort((a,b)=>a.ref.localeCompare(b.ref))
 if(isRF(tree[0].net))tree.sort((a,b)=>Number(a.ref.startsWith('C'))-Number(b.ref.startsWith('C')))
 const done=[tree.shift()],pairs=[]
 while(tree.length){
   const onlyCore=isRF(done[0].net)&&tree.some(p=>!p.ref.startsWith('C'))
   let best
   for(const a of done)for(const b of tree){
     if(onlyCore&&b.ref.startsWith('C'))continue
     const e=jobPair(a,b)
     if(!best||e.span<best.span)best=e
   }
   pairs.push(best)
   done.push(tree.splice(tree.findIndex(p=>best.ids.includes(p.id)),1)[0])
 }
 return pairs
}
export class Router{
 d; ob; all; features; used=new Set(); traces=[]; events=[]; errors=[]; counts={krt:0,fanout:0}
 constructor(solution,public config={}){
   this.d=makeBoard(solution)
   this.ob=this.d.obstacles.slice();this.features=padFeatures(this.ob)
   this.all=Object.entries(this.d.names).filter(([n,ps])=>n!=='GND'&&!pwr(n)&&ps.length>1).flatMap(([n,ps])=>netPairs(ps))
 }
 pin(ref){return this.d.pads.find(p=>key(p)===ref)}
 obsFor(n,b,cfg){
   let obs=[]
   const allow=!!cfg.allowViaInPad
   const ck={minX:b.minX-.75,minY:b.minY-.75,maxX:b.maxX+.75,maxY:b.maxY+.75}
   for(let o of this.ob){
      if(!within(o,ck))continue
      const on=o.connectedTo[0],same=on===n
      if(same){
         if(cfg.top)continue
         if(o.via)obs.push(keepoutForVias(o,n))
         else if(o.componentId&&(!allow||o.componentId==='J20'||(cfg.allowViaInPad==='host'&&o.componentId!=='U5'))){
           // A plane with a high routing cost also carries drill exclusions.
           obs.push(keepoutForVias(o,n))
         }
         continue
      }
      if(cfg.top&&!o.layers.includes('top'))continue
      if((o.componentId==='U5'||o.componentId==='Q1'||o.componentId==='U10')&&!cfg.top&&this.config.reserve&&!this.used.has(o.obstacleId)&&this.d.index[o.obstacleId].net!=='GND'&&!cfg.open){
        if(this.config.reserveSize!=null){
           const shrink=this.config.reserveSize
           obs.push({...o,layers:layers.slice(1),height:Math.max(o.height-shrink,.02),width:Math.max(o.width-shrink,.02),connectedTo:[]})
        }else
        // Reserve unused QFN escape area on signal layers until its pin is routed.
        o={...o,layers:layers}
      }
      let extra=0
      if(!isRF(n)&&isRF(on)){
        extra=.051
        if(!o.componentId&&n!=='GND')extra+=cfg.rfMargin??.24
      }
      if(o.via)extra+=Math.max(0,.1+o.drill/2-o.width/2)
      if(cfg.moreGuard&&cfg.moreGuard.includes(on))extra+=.021
      if(o.keepout)extra-=Math.min(.075,cfg.clearance-.025)
      o=stretch(o,extra)
      // KRT needs only rectangle geometry here; no net aliasing is required.
      if(o.via&&this.config.cross){
        const d=o.width
        const thin=this.config.cross
        obs.push(rect(o.center,d,thin,o.layers))
        obs.push(rect(o.center,thin,d,o.layers))
      }else obs.push({type:'rect',center:o.center,width:o.width,height:o.height,layers:cfg.top?['top']:o.layers,connectedTo:[]})
   }
   return obs
 }
 retain(t,j,info){
   const trace={...t,pcb_trace_id:'c1_'+this.traces.length,connection_name:j.name,
    viaDiameter:info.viaDiameter??.3,viaHoleDiameter:info.viaHoleDiameter??.15,sourceJob:j,solver:info.solver,parameters:info.parameters}
   this.features.push(...traceFeatures(trace))
   for(const id of j.ids)this.used.add(id)
   this.traces.push(trace)
   this.ob.push(...traceObs(trace,this.config.obstacleStep??.09))
   this.events.push({time:Date.now(),job:j,trace:trace.pcb_trace_id,solver:trace.solver})
   return trace
 }
 raw(j,cfg={}){
   const n=j.name
   const width=cfg.width??j.width??(isRF(n)?.199:.127)
   const top=cfg.top??isRF(n)
   const clearance=cfg.clearance??(isRF(n)?.150:.1)
   const viaDiameter=cfg.viaDiameter??.3,viaHoleDiameter=cfg.viaHoleDiameter??.15
   const gridStep=cfg.step??(isRF(n)?.0125:.05)
   const pads=j.ids.map(id=>this.d.index[id])
   let ps=pads.map(p=>terminal(p,{multi:!top&&!cfg.endLayer,layer:p.drill?cfg.endLayer:undefined}))
   if(j.type==='plane'){
      ps.push({...point(ps[0],PL[n])})
   }
   if(cfg.flip)ps.reverse()
   if(cfg.branch)ps=cfg.branch
   if(!cfg.branch&&!top&&j.type==='pair'&&this.config.reuse){
     for(const i of [0,1]){
       let p=ps[i]
       if(!this.used.has(p.pointId))continue
       const q=ps[1-i]
       let best=dist(p,q)+2
       for(const t of this.traces){
         if(t.connection_name!==n||!t.sourceJob.ids.includes(p.pointId))continue
         for(const vp of t.route)if(vp.route_type==='via'&&dist(vp,q)<best){
            ps[i]={x:vp.x,y:vp.y,layers:['top','bottom','inner3','inner2']}
            best=dist(vp,q)
         }
       }
     }
   }
   const pad=cfg.range??(isRF(n)?1.5:Math.min(4,1.4+j.span*.18))
   const bounds=rectBox(ps,pad,.25+Math.max(width/2,top?0:viaDiameter/2)+gridStep)
   const obstacles=this.obsFor(n,bounds,{...cfg,top,clearance})
   const guard=cfg.tight?viaDiameter:Math.max(viaDiameter,viaHoleDiameter+2*(.2-clearance))
   const s={layerCount:top?1:6,minTraceWidth:width,nominalTraceWidth:width,minViaPadDiameter:guard,minViaHoleDiameter:viaHoleDiameter,
     allowBlindAndBuriedVias:false,allowViaInPad:!!cfg.allowViaInPad,
     bounds,obstacles,connections:[{name:n,width,pointsToConnect:ps}]}
   const params={clearance,gridStep,maxIterations:cfg.its??100000,viaCost:cfg.viaCost??Math.round(1600/gridStep),
     turnCost:cfg.turnCost??Math.round(85/gridStep),layerCosts:top?[1000]:(cfg.costs??defaultCosts),hWeight:cfg.h??1.32,
     trackMargin:cfg.trackMargin??0}
   // Use a local board coordinate frame to anchor the routing grid on
   // sub-mm pins. Only a translation between coordinate systems is used.
   const origin=cfg.anchor==='start'?ps[0]:cfg.anchor==='end'?ps.at(-1):cfg.anchor?pads.find(p=>p.ref==='U5'):null
   if(origin){
     const x=origin.x,y=origin.y
     const toLocal=p=>({...p,x:rnd(p.x-x),y:rnd(p.y-y)})
     s.connections[0].pointsToConnect=ps.map(toLocal)
     s.bounds={minX:bounds.minX-x,maxX:bounds.maxX-x,minY:bounds.minY-y,maxY:bounds.maxY-y}
     s.obstacles=obstacles.map(o=>({...o,center:toLocal(o.center)}))
   }
   if(!top&&!PL[n]&&this.config.fourth){
     params.layerCosts=[...params.layerCosts]
     params.layerCosts[4]=this.config.fourth
   }
   const router=new KRT(s,params)
   this.counts.krt++
   let traces
   try{traces=router.solveSync()}catch(e){
     this.errors.push({job:j,cfg,error:e.message??String(e)})
     return
   }
   const solverTrace=traces[0]
   const t=origin&&solverTrace?{...solverTrace,route:solverTrace.route.map(p=>({...p,x:rnd(p.x+origin.x),y:rnd(p.y+origin.y)}))}:solverTrace
   if(!t?.route?.length)return
   if(traces.length!==1||!t.route.every(p=>Number.isFinite(p.x)&&Number.isFinite(p.y)))throw Error('unexpected solver output')
   if(t.route.some(p=>p.route_type==='wire'&&!['top','bottom','inner3','inner2','inner4',PL[n]].includes(p.layer)))return
   if(t.route.some(p=>p.route_type==='wire'&&p.width!==width))throw Error('solver width')
   if(t.route.some(p=>p.route_type==='via')&&top)return
   if(cfg.maxLength&&len(t)>cfg.maxLength)return
   if(cfg.maxVias!=null&&stats([t]).vias>cfg.maxVias)return
   const error=verify({...t,viaDiameter,viaHoleDiameter},this.features,cfg.allowViaInPad)
   if(error){this.errors.push({job:j,cfg,error:'clearance '+error});return}
   return {t,j,info:{solver:'@tscircuit/krt-wasm',viaDiameter,viaHoleDiameter,parameters:{...cfg,width,clearance,top,step:gridStep}}}
 }
 attempt(j,cfg={}){
   const r=this.raw(j,cfg)
   if(r)return this.retain(r.t,j,r.info)
 }
 fan(p,cfg={}){
   const n=p.net,id=p.id
   const j={name:n,ids:[id],type:'plane',span:0}
   const direction=cfg.direction??'right'
   const viaDiameter=cfg.viaDiameter??.3,viaHoleDiameter=cfg.viaHoleDiameter??.15,width=cfg.width??.16
   const clearance=cfg.clearance??Math.max(.13,.205+viaHoleDiameter/2-viaDiameter/2)
   const obstacles=this.ob.filter(o=>within(o,rectBox([p],6,0))).map(o=>{
      const same=o.connectedTo[0]===n
      const more=isRF(o.connectedTo[0])?.05:0
      if(o.via)return {...stretch(o,more),connectedTo:[]}
      if(same&&!o.componentId)return null
      return stretch(o,more)
   }).filter(Boolean)
   const s={layerCount:6,minTraceWidth:.1,nominalTraceWidth:width,minViaDiameter:viaDiameter,minViaHoleDiameter:viaHoleDiameter,
     allowViaInPad:false,allowBlindAndBuriedVias:false,bounds:rectBox([p],40,.3),obstacles,connections:[{name:n,pointsToConnect:[terminal(p)]}]}
   const bus={busId:'pl',connectionNames:[n],sourceComponentId:p.ref,direction,termination:{type:'plane',layer:PL[n]}}
   this.counts.fanout++
   let traces
   try{
     const sol=new FanoutSolver(s,{buses:[bus],traceWidth:width,viaDiameter,viaHoleDiameter,clearance,maxLayerCombinations:4})
     let steps=0
     while(!sol.solved&&!sol.failed&&steps++<500)sol.step()
     if(!sol.solved){this.errors.push({job:j,cfg,error:sol.error??'FanoutSolver: iteration limit'});return}
     traces=sol.getOutputSimpleRouteJson().traces
   }catch(e){this.errors.push({job:j,cfg,error:e.message??String(e)});return}
   if(traces.length!==1||len(traces[0])>(cfg.maxLength??1.8))return
   const error=verify({...traces[0],viaDiameter,viaHoleDiameter},this.features,false)
   if(error){this.errors.push({job:j,cfg,error:'fanout clearance '+error});return}
   return this.retain(traces[0],j,{solver:'@tscircuit/fanout-solver',viaDiameter,viaHoleDiameter,parameters:{...cfg,direction,width,clearance}})
 }
 out(){
   return {board,components:this.d.components,traces:this.traces,counts:this.counts,events:this.events,stats:stats(this.traces),config:this.config}
 }
}
