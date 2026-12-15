import {load,elements,measures,solveEdge,padObs,point} from './rlib.mjs'
import {getPads,nets} from './board.mjs'
import {verify} from './validate.mjs'
import {tap} from './route.mjs'
let p=load(process.argv[2]||'trials/run.json'),o=padObs(p.prefix),N=nets(getPads(p.prefix))
for(let t of p.traces.slice(0,Number(process.argv[3]??p.traces.length)))o.push(...elements(t))
let pp=getPads(p.prefix).filter(k=>k.ref==='U5'&&k.number!=='49')
for(let a of pp){
 const e=tap(a,'inner3')
 let ar=[]
 for(let [step,clearance,protect] of [[.04,.1,.18],[.04,.09,0],[.025,.084,0],[.025,.062,0]]){
 let tic=Date.now(),{t,error}=solveEdge(e,o,{width:.1,step,clearance,protect,viaCost:5000,turnCost:1500,hWeight:1.55,reach:.9,maxIterations:2500,layerCosts:[1000,1e6,1e6,1000,1e6,1e6]})
 if(!t){ar.push('-');continue}
 let issues=verify(t,o,{viaEdge:0,signalLayers:['top','inner3']})
 let v=t.route.find(k=>k.route_type==='via')
 ar.push((issues.length?'!':'')+(v?((v.x-a.x).toFixed(2)+','+(v.y-a.y).toFixed(2)):'?'))
 }
 console.log(point(a),a.x.toFixed(3),a.y.toFixed(3),ar.join(' '),a.net.split('/').pop())
}
