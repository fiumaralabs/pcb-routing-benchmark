import {KiCadRoutingToolsAutorouter as Router} from "@tscircuit/krt-wasm"
function attempt({obs=[],gridStep=.05,from=[0,0,'top'],to=[2,0,'top'],width=.1,layerCosts=undefined,options={},layers=6,viaCost=30000,clearance=.1}){
let srj={layerCount:layers,minTraceWidth:.1,minViaDiameter:.3,minViaHoleDiameter:.15,bounds:{minX:-4,maxX:4,minY:-4,maxY:4},obstacles:obs.map(([x,y,w,h,layer])=>({type:'rect',center:{x,y},layers:[layer||'top'],connectedTo:[],width:w,height:h})),connections:[{name:'a',nominalTraceWidth:width,pointsToConnect:[from,to].map(([x,y,layer])=>({x,y,layer}))}]}
try {let r=new Router(srj,{gridStep,clearance,viaCost,layerCosts,...options}).solveSync();console.log(JSON.stringify(r[0].route.map(t=>t.route_type==='wire'?[t.x,t.y,t.layer]:'via')))}catch(e){console.log('error',e.toString().slice(0,95))}
}
let t=[1,0,.4,8]
for(let layerCosts of [[1000,1e6,1000,1000,1000,1000],[1000,3000,1000,1000,2000,1100],[1,1,1,1,1,1],[0,2,1,1,1,1],undefined])attempt({obs:[t],layerCosts})
for(let layer of ['inner1','inner4','bottom']){
 attempt({obs:[[0,0,.2,.3,layer]],to:[0,0,'inner2']})
 attempt({obs:[[0,0,.2,.3,layer],[2,0,.2,.3,layer],t]})
 attempt({obs:[[0,0,9,9,layer],t]})
}
for(let gridStep of [.02,.025,.04,.05])for(let dist of [.1,.13,.16,.18,.20])attempt({gridStep,obs:[[.35,dist+.1,.3,.2]]})
