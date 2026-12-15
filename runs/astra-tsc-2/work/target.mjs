import fs from 'node:fs'
let jobs=[]
const pick=a=>a[Math.floor(random()*a.length)]
let seed=+process.argv[3]||21903
const random=()=>{seed=Math.imul(seed,1664525)+1013904223>>>0;return seed/4294967296}
for(let i=0;i<Number(process.argv[2]||120);i++){
 let [gnd,initmethod,useBottom]=pick([[5,1,true],[5,1,true],[5,1,true],[5,1,true],[3,1,false],[5,2,true]])
 const pre=pick(['C2 C3 U1 L1 U10 J10','C1 C4 C2 C3 U1 L1 U10 J10','U10 J10 U1 L1 C1 C4 C2 C3','U1 L1 C2 C3 U10 J10','U10 J10 C2 C3 U1 L1','C1 C4 C2 C3 U10 J10 U1 L1'])
 const rf=pick(['L4 L5 L6 J2 Y1','L4 L5 L6 J2 Y1','Y1 L4 L5 L6 J2','L4 L5 L6 Y1 J2'])
 const core=pick(['Y2 U8 '+rf,'U8 Y2 '+rf,rf+' Y2 U8','Y2 '+rf+' U8'])
 let o={first:'U3 U5 J1 '+core+' '+pre+' C8 C9 L3',gnd,initmethod,useBottom,host:pick([false,1,false]),fast:pick([4,4,5,6]),initgap:pick([2.44,2.52,2.65,2.75,2.81,1.9]),gndhost:pick([2,2,false]),hostgap:pick([.8,.85,.96,1.04,1.2,1.24,1.55]),hostmethod:pick([0,1,1,2]),local:true,retry:true,limit:21,sw:true,buck:pick([1,2,2,3]),gnss:pick([false,true,true]),safeJ:pick([false,true,true]),gap:pick([.02,.04,.06,.08]),method:pick([1,1,1,2,0]),corners:pick([true,false,false])}
 jobs.push(o)
}
fs.writeFileSync('trials/jobs.json',JSON.stringify(jobs))
