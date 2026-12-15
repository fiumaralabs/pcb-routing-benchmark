import {params,score,summary} from './variants'
import {pack} from './pack'
import {write,read,dist,placedPads} from './board'
let seed=1
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
const pick=<T>(q:T[])=>q[Math.floor(rand()*q.length)]
const orders=[
 'L3 C40 C41 C42 C8 C9 C1 C4 C5 C6 C7 C2 C3 C22 C26 C43 C35 FB2 C36 C37 C39 C31 C32 C33 C34 C30 C80 C81 R33 C44 Q1',
 'C4 C5 C6 C7 C1 C2 C3 R74 R75 C40 C41 C42 C22 L3 C8 C9 C43 C35 FB2 C36 C37 C39 C31 C32 C33 C34 C30 C80 C81 R33 C44 Q1',
 'C40 C41 C42 C4 C5 C6 C7 C1 C2 C3 C8 C9 C30 L3 C35 FB2 C36 C37 C39 C31 C32 C33 C34 C22 C26 C43 C80 C81 Q1 R33 C44',
 'C40 C41 C42 L3 FB2 C35 C36 C39 C37 C34 C31 C32 C33 C30 C8 C9 C4 C5 C6 C7 C1 C2 C3 C22 C26 C43 C80 C81 R33 C44 Q1',
]
const common='R68 R69 R70 R71 R72 R73 R74 R75 R80 R81 R30 R31 R32 R34 R66 R67 R90 R91 R27 C45 C23 C24 C25 C27 C28 C29'
export function variant(i){
 seed=i*13297+564
 const g0=pick([2.9,2.95,3,3.05,3.1,3.15,3.2,3.25,3.3,3.35,3.4])
 const s=pick([0,0,1,2]),s5=pick([0,1,2]),host=pick([0,1,2,3,4,5,6])
 const gap=pick([.018,.025,.04,.05,.06,.085])
 const extra5=pick([0,0,0,.1,.25,.35,.55,.72,.95])
 const ms5=pick([0,0,.075,.15,.23])
 const edge=pick([.3,.4,.5])
 const macro=pick(['U8 L4 J2 J1 U1 U10 J10','L4 J2 U8 J1 U10 J10 U1','U8 L4 J2 J1 U10 J10 U1','U8 L4 J2 J1 U1 U10 J10','U8 J1 L4 J2 U1 U10 J10'])
 const power=pick(['U1 L1 C8 C9','U1 L1 C8 C9','U1 L1','L1 U1 C8 C9'])
 const sim='R21 R22 R23 R24 R25 R26'
 const order=pick([sim+' C22 '+pick(orders),pick(orders)+' '+sim,'R24 R25 R26 '+pick(orders)+' R21 R22 R23'])+' '+common
 return {g0,gap,s5,host,s,extra5,ms5,edge,macro,power,order:[...new Set(order.split(' '))].join(' '),local:rand()>.5,sm:pick([0,0,1,2]),gs:pick([0,0,1]),gmac:pick([gap,.1,.15]),gap5:pick([gap,.1,.25]),gnss:rand()>.15?'U10 J10':'U10'}
}
const [mode,base,n,step]=process.argv.slice(2)
let list=[]
if(mode==='fine'||mode==='near')list=read('cache/near-configs.json')
for(let i=+base;i<+n;i+=+step){
 try{
   const o=mode==='fine'||mode==='near'?list[i]:variant(i)
   const v=params({...o,partial:mode==='macro'||mode==='near'})
   const result=pack(v)
   if(result.failed){console.log(JSON.stringify({i,failed:result.stopped,error:result.error}));continue}
   const q=score(result.pack)
   const cs=placedPads(result.pack)
   const pos=cs.filter(c=>/^(U|Y|J[12]$|L4|L1|L3|C22|C30|R26)/.test(c.ref)).map(c=>[c.ref,c.rotation,+c.center.x.toFixed(2),+c.center.y.toFixed(2)].join(':')).join(' ')
   const val={i,summary:summary(q),pos,q,o}
   console.log(JSON.stringify(val))
 }catch(err){console.log(JSON.stringify({i,error:String(err),failed:'exception'}))}
}
