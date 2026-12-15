import fs from 'node:fs'
let jobs=[]
const pick=a=>a[Math.floor(random()*a.length)]
let seed=+process.argv[3]||21903
const random=()=>{seed=Math.imul(seed,1664525)+1013904223>>>0;return seed/4294967296}
for(let i=0;i<Number(process.argv[2]||32);i++){
 const b=pick(['f39','f70','f39','f39'])
 const base=JSON.parse(fs.readFileSync('trials/'+b+'.json')).o
 const pre=pick(['C1 C4 C2 C3 U1 L1 U10 J10','C1 C4 C2 C3 U10 J10 U1 L1','C1 U10 J10 U1 L1 C4 C2 C3','U10 J10 C1 C4 C2 C3 U1 L1'])
 const core=pick(['L4 L5 L6 J2 Y1 Y2 U8','L4 L5 L6 Y1 J2 Y2 U8'])
 let o={...base,first:'U3 U5 J1 '+core+' '+pre+' C8 C9 L3 C40 C41 C42 C35 FB2 C36 C37 C39 C31 C32 C33 C34 C43 C22 C80 C81 C30 C5 C6 C7',initgap:pick([2.46,2.52,2.6,2.65,2.73]),hostgap:pick([1.51,1.53,1.56,1.6]),limit:27,buck:pick([1,4]),safeJ:true,gap:pick([.025,.04,.05,.06]),method:2,match:pick([1,1,1,2]),rfMargin:pick([.08,.12,.16,.2]),outCap:true}
 jobs.push(o)
}
fs.writeFileSync('trials/jobs5.json',JSON.stringify(jobs))
