import fs from 'node:fs';
import { Resvg } from '@resvg/resvg-js';
const src=process.argv[2],dest=process.argv[3],width=Number(process.argv[4]||2400);
const renderer=new Resvg(fs.readFileSync(src,'utf8'),{fitTo:{mode:'width',value:width},background:'#ffffff'});
fs.writeFileSync(dest,renderer.render().asPng());console.log(dest);
