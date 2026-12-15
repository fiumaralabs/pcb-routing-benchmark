import {KiCadRoutingToolsAutorouter as Router} from "@tscircuit/krt-wasm"
function route({from=[0,0,'top'],to=[1,0,'top'],obs=[],gridStep=.05,viaCost=30000,layers=6,layerCosts=undefined,width=.1,clearance=.1,minViaDiameter=.3,options={},minViaHoleDiameter=.15}){
let srj={layerCount:layers,minTraceWidth:.1,minViaDiameter,minViaHoleDiameter,bounds:{minX:-16,maxX:16,minY:-15,maxY:15},obstacles:obs.map(([x,y,w,h,layer])=>({type:'rect',center:{x,y},layers:[layer||'top'],connectedTo:[],width:w,height:h})),connections:[{name:'a',nominalTraceWidth:width,pointsToConnect:[from,to].map(([x,y,layer])=>({x,y,layer}))}]}
try {let r=new Router(srj,{gridStep,clearance,viaCost,layerCosts,...options}).solveSync();console.log(JSON.stringify(r[0].route.map(t=>t.route_type==='wire'?[t.x,t.y,t.layer]:'via')))}catch(e){console.log('error',e.toString().slice(0,200))}
}
for(let layers of [1,2,6]){
 for(let gap of [.12,.14,.15,.16,.17,.19,.2]) route({layers,obs:[[.5,.1+gap,.2,.2],[.5,-.1-gap,.2,.2]]})
}
for(let minViaDiameter of [.3,.4,.6])for(let dist of [.1,.2,.25,.3,.4,.45])route({minViaDiameter,obs:[[0,dist+.1,.9,.2]],to:[0,0,'inner2']})
for(let layerCosts of [undefined,[1,20000,1,1,1,1],[1,1,2,2,2,2]])route({to:[2,0,'top'],obs:[[1,0,.4,8]],layerCosts})
