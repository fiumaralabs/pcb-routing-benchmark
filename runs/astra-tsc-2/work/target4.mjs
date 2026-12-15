import fs from 'node:fs'
let jobs=[]
const pick=a=>a[Math.floor(random()*a.length)]
let seed=+process.argv[3]||21903
const random=()=>{seed=Math.imul(seed,1664525)+1013904223>>>0;return seed/4294967296}
for(let i=0;i<Number(process.argv[2]||72);i++){
 const b=pick(['d54','d42','d54','d29'])
 const base=JSON.parse(fs.readFileSync('trials/'+b+'.json')).o
 const pre=pick(['C2 C3 U1 L1 U10 J10','C1 C4 C2 C3 U1 L1 U10 J10','U10 J10 U1 L1 C1 C4 C2 C3','U1 L1 C2 C3 U10 J10','U10 J10 C2 C3 U1 L1','C1 C4 C2 C3 U10 J10 U1 L1'])
 const rf=pick(['L4 L5 L6 J2 Y1','L4 L5 L6 J2 Y1','L4 L5 L6 Y1 J2'])
 const core=rf+' Y2 U8'
 let o={...base,first:'U3 U5 J1 '+core+' '+pre+' C8 C9 L3 C40 C41 C42',initgap:pick([2.46,2.52,2.65,2.65,2.73]),hostgap:pick([.8,.89,.94,.96,1.04,1.34,1.54]),limit:25,buck:pick([1,4]),safeJ:true,gap:pick([.02,.04,.06,.08]),method:2,match:pick([1,1,1,2]),rfMargin:pick([.08,.12,.16,.2]),outCap:true}
 jobs.push(o)
}
fs.writeFileSync('trials/jobs4.json',JSON.stringify(jobs))
