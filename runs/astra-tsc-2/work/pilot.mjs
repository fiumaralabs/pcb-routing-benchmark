import {load,save,measures,elements,point,solveEdge,padObs,routeId} from './rlib.mjs'
import {parts,getPads,rectOf,dist,mst,nets,rf,power,round} from './board.mjs'
let board=load('placement.json'),obs=padObs(board.prefix),N=nets(getPads(board.prefix)),traces=[]
for(let n of Object.keys(N).filter(n=>rf.has(n)||/HOST_X|HOST_DCC|U1_SW|MODEM_USB_D|FLASH_SCK|CARRIER_UART/.test(n))){
 for(const edge of mst(N[n])){
  const opts=rf.has(n)?{step:.025,width:.199,viaCost:1e6,onlyTop:true,turnCost:5000,reach:1.75}:/HOST_X/.test(n)?{step:.025,width:.127,viaCost:110000,turnCost:5000}:/U1_SW/.test(n)?{step:.025,width:.27}:{step:.04}
  let st=performance.now(),{t,error}=solveEdge(edge,obs,opts)
  console.log(n,point(edge.a),point(edge.b),Math.round(performance.now()-st),error?.slice(0,115)||[measures([t]),t.route.map(p=>p.route_type==='via'?'v'+p.to_layer:p.x+','+p.y).join(' ')])
  if(t){obs.push(...elements(t));traces.push(t)}
 }
}
save('trials/pilot.json',{...board,traces})
