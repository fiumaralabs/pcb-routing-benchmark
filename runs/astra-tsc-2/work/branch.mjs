import {load,save,measures,elements,point,solveEdge,padObs,routeId,isEdge} from './rlib.mjs'
import {getPads,mst,nets,rf,power,round,dist,board,layers} from './board.mjs'
import {info,linkVia,reach,paired,escape,span,clusters,paths,asPort} from './breakout.mjs'
import {objects,trials,attach} from './close.mjs'
import {connectPlane,localLink} from './planes.mjs'
import {probe} from './plan.mjs'
const d=load(process.argv[2]||'trials/feed.json'),opts=JSON.parse(process.argv[4]||'{}')
const pp=getPads(d.prefix)
let items=opts.items??['C26.2','C40.2','C31.1','C31.2','C80.2','C22.2','U10.F1','C35.2','Q1.1']
let remove=opts.remove??['GPIO2','SIM1_VOUT','SIM2_CLK','SIM2_CLK_RAW','GNSS_HOST_RX','GPIO1_AIN1','CARRIER_I2C_SCL','FLASH_RESET','CARRIER_SPI_SCK']
let removedNets=remove.map(net=>pp.find(p=>p.net?.split('/').pop()===net).net)
d.traces=d.traces.filter(t=>!(removedNets.includes(t.connection_name)||t.link.startsWith('U5.10:25 ~ land')||items.some(id=>t.link.startsWith(id+':')&&t.link.includes('~ inner'))))
const o=objects(d)
for(let id of items){
 let a=pp.find(p=>point(p)===id)
 let res=connectPlane(a,o,{vip:opts.vip??true})
 if(res){console.log('connected',id,res.length,res.vip);o.push(...elements(res.t));d.traces.push(res.t)}
 else console.log('FAILED',id)
}
info(d)
save('trials/prebranch.json',d)
if(!opts.halt){
 for(let n of removedNets)if(!attach(d,n,{four:true,...opts}))console.log('FAILED',n)
 info(d)
 save(process.argv[3]||'trials/branch.json',d)
}
