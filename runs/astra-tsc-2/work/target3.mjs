import fs from 'node:fs'
const base=JSON.parse(fs.readFileSync('trials/b8.json')).o
let jobs=[]
const pick=a=>a[Math.floor(random()*a.length)]
let seed=+process.argv[3]||21903
const random=()=>{seed=Math.imul(seed,1664525)+1013904223>>>0;return seed/4294967296}
for(let i=0;i<Number(process.argv[2]||72);i++){
 const pre=pick(['C2 C3 U1 L1 U10 J10','C1 C4 C2 C3 U1 L1 U10 J10','U10 J10 U1 L1 C1 C4 C2 C3','U1 L1 C2 C3 U10 J10','U10 J10 C2 C3 U1 L1','C1 C4 C2 C3 U10 J10 U1 L1'])
 const rf=pick(['L4 L5 L6 J2 Y1','L4 L5 L6 J2 Y1','Y1 L4 L5 L6 J2','L4 L5 L6 Y1 J2'])
 const core=pick([rf+' Y2 U8','Y2 '+rf+' U8'])
 let o={...base,first:'U3 U5 J1 '+core+' '+pre+' C8 C9 L3',initgap:pick([2.5,2.52,2.65,2.65,2.78,2.81]),hostgap:pick([.8,.94,1.04,1.2,1.3,1.46]),hostmethod:pick([0,1,1]),gndhost:3,fast:pick([5,5,4]),limit:21,sw:true,buck:pick([1,4]),gnss:true,bond:pick([1,2,2]),safeJ:pick([false,true,true]),gap:pick([.02,.04,.06,.08]),method:pick([1,1,2,2,0]),corners:false}
 jobs.push(o)
}
fs.writeFileSync('trials/jobs2.json',JSON.stringify(jobs))
