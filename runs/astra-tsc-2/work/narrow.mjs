import {KiCadRoutingToolsAutorouter as Router} from "@tscircuit/krt-wasm"
function attempt({obs=[],gridStep=.05,from=[0,0,'top'],to=[2,0,'top'],width=.1,layerCosts=undefined,options={},layers=6,viaCost=30000,clearance=.1}){
let srj={layerCount:layers,minTraceWidth:.1,minViaDiameter:.3,minViaHoleDiameter:.15,bounds:{minX:-4,maxX:4,minY:-4,maxY:4},obstacles:obs.map(([x,y,w,h,layer])=>({type:'rect',center:{x,y},layers:[layer||'top'],connectedTo:[],width:w,height:h})),connections:[{name:'a',nominalTraceWidth:width,pointsToConnect:[from,to].map(([x,y,layer])=>({x,y,layer}))}]}
try {let r=new Router(srj,{gridStep,clearance,viaCost,layerCosts,...options}).solveSync();console.log(JSON.stringify(r[0].route.map(t=>t.route_type==='wire'?[t.x,t.y,t.layer]:'via')))}catch(e){console.log('error',e.toString().slice(0,95))}
}
for(const width of [.1,.127,.199,.3]){
 for(let gridStep of [.025,.04,.05]){
  console.log(width,gridStep)
  attempt({gridStep,width,obs:[[0,0,.2,.3,'inner1']],to:[0,0,'inner2']})
  attempt({gridStep,width,obs:[[0,0,.2,.3,'inner1'],[2,0,.2,.3,'inner1'],[1,0,.4,8]]})
 }
}
for(let pad of [.2,.4]){
 for(const width of [.1,.127,.199]){
 attempt({width,gridStep:.025,obs:[[0,.4,pad,.2],[0,-.4,pad,.2]],to:[.5,0,'top']})
 }
}
