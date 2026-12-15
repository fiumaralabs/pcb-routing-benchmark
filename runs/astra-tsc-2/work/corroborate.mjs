import {load,elements,measures,point,padObs,save} from './rlib.mjs'
import {getPads,parts,dist,layers,rf,power,rectOf} from './board.mjs'
import {geometry,verify} from './validate.mjs'
import {scan} from './score.mjs'
const d=load('solution.json')
const o=padObs(d.prefix),vias=[],errors=[]
for(let t of d.traces){
 const els=elements(t)
 for(let v of els.filter(s=>s.kind==='via')){
  let list=o.filter(p=>p.kind==='pad').map(p=>({p,dist:geometry(p,v)})).sort((a,b)=>a.dist-b.dist)
  let {p,dist}=list[0]
  vias.push({net:t.connection_name,x:v.x,y:v.y,pad:p.id,edge_distance_mm:+dist.toFixed(7),drill_margin_mm:+(dist-.5*v.hole).toFixed(7),annulus_margin_mm:+(dist-.5*v.d).toFixed(7)})
 }
 errors.push(...verify(t,o,{viaEdge:.125,signalLayers:layers}))
 o.push(...els)
}
if(errors.length)throw Error(JSON.stringify(errors.slice(0,3)))
let zero=vias.filter(v=>v.drill_margin_mm<=0)
if(zero.length)throw Error('drilled land')
const q=load('verification.json')
const ts=d.traces
const xtal=Object.fromEntries(ts.filter(t=>t.connection_name.includes('HOST_X')).map(t=>[t.connection_name,measures([t])]))
q.routing.crystals=xtal
q.routing.switch_node_mm=measures(ts.filter(t=>t.connection_name.includes('U1_SW'))).len
q.routing.drills_overlapping_smd_pads=zero.length
q.routing.closest_drill_to_pad_mm=Math.min(...vias.map(v=>v.drill_margin_mm))
q.routing.adjacent_annuli=vias.filter(v=>v.annulus_margin_mm<0)
q.routing.bends_by_router_trace=scan(ts)
q.rf.sample_count=Object.values(q.rf.nets).reduce((s,q)=>s+q.reference.samples,0)
q.rf.sample_misses=Object.values(q.rf.nets).reduce((s,q)=>s+q.reference.outside,0)
q.rf.shield_to_ground_via=getPads(d.prefix).filter(p=>p.net==='GND'&&['J1','J2','J10'].includes(p.ref)).map(p=>({pad:p.id,mm:+Math.min(...vias.filter(v=>v.net==='GND').map(v=>geometry(p,{...v,kind:'via'}))).toFixed(5)}))
let stamps=[...new Set(ts.map(t=>t.connection_name))]
console.log('RF',q.rf.sample_count,q.rf.sample_misses,'minimum margin',q.routing.closest_drill_to_pad_mm,'ground connections',q.rf.shield_to_ground_via.map(q=>q.mm),'xtals',xtal)
save('verification.json',q)
