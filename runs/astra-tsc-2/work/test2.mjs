import {KiCadRoutingToolsAutorouter as Router,getKiCadRoutingToolsVersion} from "@tscircuit/krt-wasm"
console.log(getKiCadRoutingToolsVersion())
for (let l of [['top'],['inner1'],['top','inner1','inner2','inner3','inner4','bottom']]) {
let srj={layerCount:6,minTraceWidth:.1,minViaDiameter:.3,minViaHoleDiameter:.15, bounds:{minX:-16,maxX:16,minY:-15,maxY:15},obstacles:[{type:'rect',center:{x:1,y:0},layers:['top'],connectedTo:[],width:1,height:10}],connections:[{name:'a',nominalTraceWidth:.199,pointsToConnect:[{x:0.007,y:0.065,layer:'top'},{x:2.33,y:.102,layer:l[0]}]}]}
try {let r=new Router(srj,{gridStep:.05,clearance:.1,viaCost:10000}).solveSync();console.log(JSON.stringify(r))}catch(e){console.log(e)}
}
