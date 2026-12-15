const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert')
const html=fs.readFileSync('review/report.html','utf8')
const scripts=Array.from(html.matchAll(/<script>([\s\S]*?)<\/script>/g),m=>m[1])
const data=JSON.parse(scripts[0].slice(scripts[0].indexOf('=')+1,-1))
const code=scripts[1].slice(scripts[1].indexOf('function normalizedStatus'),scripts[1].indexOf('function renderLayers'))
const make=tag=>({tag, textContent:'',parentElement:{},dataset:{},children:[],append(...list){this.children.push(...list)},replaceChildren(...list){this.children=list}})
const tab={}
vm.runInNewContext(code+'\nrenderBom(report)',{report:data.report,document:{createElement:make},$:id=>tab[id]??=make(id)},{timeout:2000})
const rows=tab['#bom-rows'].children
assert.equal(rows.length,78)
const txt=c=>c.children.find(n=>n.tag==='strong').textContent
const source=fs.readFileSync('out/c1-bom.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split('"')[1])
assert.deepEqual(rows.map(row=>txt(row.children[0])).sort(),source.sort())
for(let row of rows){
 assert.equal(row.children.length,8)
 for(let field of row.children.slice(2,7)) assert.equal(txt(field),'Not checked')
}
console.log(tab['#bom-status'].textContent,tab['#bom-note'].textContent,rows.length*5,'unchecked fields verified')
for(let r of [0,74,77]) console.log(rows[r].children.map(txt))
