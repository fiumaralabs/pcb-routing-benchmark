import {Resvg} from '@resvg/resvg-js'
import fs from 'node:fs'
const [src,dest,width,background]=process.argv.slice(2)
let svg=fs.readFileSync(src,'utf8')
fs.writeFileSync(dest,new Resvg(svg,{fitTo:{mode:'width',value:+width||2800},background:background||'#fff'}).render().asPng())
