import {solve} from './place.mjs'
import {inspect} from './show.mjs'
import fs from 'node:fs'
let s=JSON.parse(fs.readFileSync('trials/'+process.argv[2]+'.json'))
let o={...s.o,retry:true,limit:78,...JSON.parse(process.argv[4]||'{}')}
let sol=solve(o)
console.log(sol.failed,sol.prefix.length,inspect(sol.prefix,'trials/'+process.argv[3]))
fs.writeFileSync('trials/'+process.argv[3]+'.json',JSON.stringify(sol,null,1))
console.log(sol.record.filter(r=>r.error).slice(-3))
