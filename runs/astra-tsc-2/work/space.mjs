import {solve} from './place.mjs'
import {load,save} from './rlib.mjs'
import {inspect} from './show.mjs'
import {board} from './board.mjs'
const p=load('placement.json')
for(let [hostLt,hostRt] of JSON.parse(process.argv[2]||'[[0.3,0.42],[0.2,0.35],[0.22,0.45],[0.35,0.5],[0.3,0.62],[0.15,0.6],[0,0.55],[0.4,0.4]]')){
 let q=solve({...p.o,hostLt,hostRt})
 let {rf,med,xtal,pwr,signals,cap,overlap}=inspect(q.prefix)
 console.log(hostLt,hostRt,q.prefix.length,rf,xtal,med,cap,pwr,signals,overlap)
 if(q.prefix.length===78)save('trials/space'+hostLt+'-'+hostRt+'.json',{...q,board})
}
