import {load,elements,measures,solveEdge,point,save} from './rlib.mjs';import {getPads,nets,dist,layers,rf,power} from './board.mjs'
import {objects} from './close.mjs';import {verify,geometry} from './validate.mjs';import {clusters,paired,reach,info} from './breakout.mjs'
import {blockers,pairCandidates,trialOptions,localAccess,sweep} from './fabric.mjs'
import {supply} from './setup.mjs'
const args=JSON.parse(process.argv[4]||'{}')
const d=load(process.argv[2]||'trials/b6.json')
let redo=args.nets??['GNSS_F9']
d.traces=d.traces.filter(t=>!redo.includes(t.connection_name.split('/').pop()))
let pp=getPads(d.prefix),o=blockers(d)
for(let id of args.pins??['U10.A9','U10.E9','U10.F9']){
 let a=pp.find(p=>point(p)===id)
 let t=a.net==='GND'?supply(a,o):localAccess(a,o)?.t
 if(!t){console.log('no access',id);continue}
 d.traces.push(t);o.push(...elements(t))
 const via=elements(t).find(x=>x.kind==='via')
 console.log(id,via?.x,via?.y,measures([t]).len)
}
if(!args.halt)sweep(d,{allowed:['top','inner2','inner3','inner4','bottom'],lc:[1000,1e6,1000,1250,1090,1050],verbose:true,...args})
save(process.argv[3]||'trials/rf1.json',d)
