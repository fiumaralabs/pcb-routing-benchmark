import {solve} from './place.mjs'
import {inspect} from './show.mjs'
import fs from 'node:fs'
for(let name of process.argv.slice(2))for(let match of [1,2]){
 let s=JSON.parse(fs.readFileSync('trials/'+name+'.json'))
 let sol=solve({...s.o,match,rfMargin:.20,outCap:true,limit:24})
 console.log(name,match,sol.failed,sol.prefix.slice(4,14).map(c=>[c.componentId,...Object.values(c.center).map(x=>+x.toFixed(2)),c.ccwRotationOffset].join('/')).join(' '),inspect(sol.prefix).rf)
}
