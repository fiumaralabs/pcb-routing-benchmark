import {getPads,nets,power,rf} from './board.mjs'
import fs from 'node:fs'
let place=JSON.parse(fs.readFileSync('placement.json'))
for(let [n,pp] of Object.entries(nets(getPads(place.prefix))).filter(([n,p])=>p.length>1&&n!=='GND'))console.log(n,pp.map(p=>p.ref+'.'+p.number).join(' '))
