import {solve} from './place.mjs'
import {inspect} from './show.mjs'
import fs from 'node:fs'
let arr=[]
let orders=['U8 L4 L5 L6 J2 Y1 Y2 U10 J10 C2 C3 U1 L1','L4 L5 L6 J2 Y1 U8 U10 J10 Y2 C2 C3 U1 L1','U10 J10 U8 L4 L5 L6 J2 Y1 Y2 C2 C3 U1 L1','Y1 L4 L5 L6 J2 U8 Y2 U10 J10 C2 C3 U1 L1','Y2 U8 Y1 L4 L5 L6 J2 U10 J10 C2 C3 U1 L1','U8 L4 L5 L6 J2 Y1 Y2 C2 C3 U1 L1 U10 J10']
for(let [gnd,initmethod,useBottom] of [[5,1,true],[5,2,true],[1,2,false],[1,0,false]])for(let [gndhost,hostmethod,hostgap] of [[true,1,.95],[false,1,1.1],[true,2,1.15],[true,0,.4],[false,0,1.35]]){
 let group=[]
 for(let [i,ord] of orders.entries()){
  let o={gnd,initmethod,useBottom,gndhost,hostmethod,hostgap,initgap:2.55,first:'U3 U5 J1 '+ord,local:true,limit:18,retry:false}
  let sol=solve(o)
  let sc=inspect(sol.prefix)
  let v=sc.rf*6+sc.xtal*2+sc.pwr+sc.signals*.3+sc.flash*.6+sc.cap*1.5+sc.rfMax*10+sc.overlap*10000+(18-sol.prefix.length)*300
  let id='trials/e'+arr.length
  arr.push({v,id,o,sc})
  fs.writeFileSync(id+'.json',JSON.stringify(sol))
  group.push((sol.failed||'-')+':'+sol.prefix.length)
 }
 console.log(gnd,initmethod,gndhost,hostmethod,hostgap,group.join(' '))
}
arr.sort((a,b)=>a.v-b.v)
fs.writeFileSync('trials/conf.json',JSON.stringify(arr))
for(let {v,id,sc} of arr.slice(0,10))console.log(id,v.toFixed(2),Object.values(sc).join(' '))
