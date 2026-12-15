import {solve} from './place.mjs'
import {parts,getPads,rectOf,dist,mst,nets} from './board.mjs'
for(let gnd of [1,2,3,4,5])for(let initmethod of [0,1,2]){
 let p=solve({initmethod,initgap:2.55,gnd,gndhost:true,limit:4,hostgap:.9,first:'U3 U5 J1'})
 console.log(gnd,initmethod,p.prefix.slice(1).map(c=>[c.componentId,...Object.values(c.center).map(x=>+x.toFixed(2)),c.ccwRotationOffset]),p.failed??'')
}
