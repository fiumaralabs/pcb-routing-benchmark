import {pack} from './pack'
import {placedPads,write,read,board,parts,dist,pwr,isRF,nets,short,cpads} from './board'
const RFgroup='L4 L5 L6'
const us5=['SPI_M|SPI_SCK|GPIO[01]|SIM1|GPIO5|I2C','SPI|GPIO|UART|SIM1|I2C','SPI_M|SPI_SCK|GPIO[01]|SIM1|GPIO5|I2C|UART','SPI_M|SPI_SCK|GPIO[01]|SIM1|I2C','SPI_M|SPI_SCK|GPIO[01]|SIM1|GPIO5|UART','SPI|GPIO[01]|SIM1|GPIO5|I2C','SPI_M|SPI_SCK|GPIO[01]|SIM1|GPIO5|I2C|UART|GPIO4',null]
export function params(o={}){
 const {g0=3.1,gap=.05,gs=0,gap5=gap,extra5=0,groupGap=gap,edge=.38,host=0,s=0,s5=0,power='U1 L1 C8 C9',modem='U3',gnss='U10 J10',hostGroup='U5 Y2 Y1',match=RFgroup,ms5=0.0,ms4=0.075,macro='U8 L4 J2 J1 U1 U10 J10',gmac=gap,local=true}=o
 const groups=[power,gnss,hostGroup,match,modem].filter(s=>s.includes(' '))
 const margins={L4:[0,ms4],L5:[0,ms4],L6:[0,ms4],U5:[ms5,ms5]}
 const order=o.order??'L3 C40 C41 C42 C8 C9 C2 C30 C3 C1 C4 C5 C6 C7 C22 C26 C43 C35 FB2 C36 C37 C39 C31 C32 C33 C34 C80 C81 R33 C44 Q1 R21 R22 R23 R24 R25 R26 R68 R69 R70 R71 R72 R73 R74 R75 R80 R81 R30 R31 R32 R34 R66 R67 R90 R91 R27 C45 C23 C24 C25 C27 C28 C29'
 const stages=[{order:'U5',s:s5,gap:gap5,extra:extra5,deprioritize:us5[host]},{order:macro,gap:gmac,s:o.sm??s},...o.partial?[]:[{order,b:o.b??0,s}]]
 return {groups,margins,gap,gs,g0,edge,groupGap,locSim:local,stages,partial:!!o.partial,rotations:o.rotations,groupRotations:o.groupRotations}
}
function minPair(ps,qs){return Math.min(...ps.flatMap(p=>qs.map(q=>dist(p,q))))}
export function score(pack){
 const cs=placedPads(pack),C=Object.fromEntries(cs.map(c=>[c.ref,c]))
 const ps=cs.flatMap(c=>c.pads.filter(p=>p.layers.length))
 const ns=Object.groupBy(ps,p=>p.net)
 const dv=(r,s)=>dist(ps.find(p=>p.id.startsWith(r+'#')),ps.find(p=>p.id.startsWith(s+'#')))
 const rf=Object.entries(ns).filter(([n])=>isRF(n)).reduce((d,[n,p])=>{
   const m=p.filter(q=>!q.ref.startsWith('C'))
   if(m.length!=2)return d+12
   return d+dist(...m)+(p.length>2?.38*minPair(m,p.filter(q=>q.ref.startsWith('C'))):0)
 },0)
 let total=0,x=0,clk=0,usb=0
 const air={}
 for(const [k,l] of Object.entries(ns)){
   if(k==='GND'||pwr(k)||l.length<=1)continue
   let orig=l.slice(),tree=[orig.shift()],d=0
   while(orig.length){
     let bestD=Infinity,idx=-1
     for(let i=0;i<orig.length;i++)for(const p of tree){let dl=dist(orig[i],p);if(dl<bestD){bestD=dl;idx=i}}
     d+=bestD;tree.push(...orig.splice(idx,1))
   }
   air[short(k)]=d
   if(/HOST_X/.test(k))x+=d
   if(/FLASH_(CS|MOSI|MISO|SCK)/.test(k))clk+=d
   if(/USB_D/.test(k))usb+=d
   total+=d
 }
 const powerCaps={}
 for(const c of cs.filter(c=>c.ref.startsWith('C'))){
   const cap=c.pads.find(p=>p.n==='1')
   const dest=ns[cap.net].filter(p=>p.ref.startsWith('U'))
   if(dest.length)powerCaps[c.ref]=minPair([cap],dest)
 }
 const dists=Object.values(powerCaps).sort((a,b)=>a-b)
 const dec=dists.length?dists.reduce((s,d)=>s+d,0):0
 const median=dists[Math.floor(dists.length/2)]??0
 const u3=C.U3,u5=C.U5
 const bank=Object.entries(powerCaps).filter(([k])=>['C1','C4','C5','C6','C7'].includes(k)).reduce((s,[,d])=>s+d,0)
 const sw=air.U1_SW??5
 const usbDelta=Math.abs(air.MODEM_USB_DP-air.MODEM_USB_DN)
 const dhost=air.HOST_DCC??0
 const pdec=Object.entries(powerCaps).reduce((s,[k,d])=>s+Math.max(0,d-3.5)**1.5,0)
 const imp= (dec+median*3)+.45*pdec+bank*.35+sw*4+dhost*2.7
 const value=total*.7+x*5+clk*.55+usb*.45+usbDelta*1.6+rf*9+imp
 return {score:value,rf,total,x,clk,usb,imp,dec,median,air,powerCaps}
}
export const summary=q=>[q.score,q.total,q.rf,q.x,q.clk,q.usb,q.imp,q.dec,q.median].map(x=>x.toFixed(2)).join(' ')
if(import.meta.main){
 const o=JSON.parse(process.argv[2]??'{}')
 const v=params(o)
 const out=pack(v)
 if(out.failed){console.log('FAIL',out.stopped,out.error);process.exit(1)}
 console.log(out.pack.map(c=>[c.componentId,c.ccwRotationOffset,+c.center.x.toFixed(2),+c.center.y.toFixed(2)].join(':')).join(' '))
 const q=score(out.pack)
 console.log(summary(q),q.powerCaps)
 write('tmp/pack.json',{...out,q,o})
}
