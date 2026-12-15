import fs from 'node:fs';import {Resvg} from '@resvg/resvg-js';
fs.writeFileSync(process.argv[3],new Resvg(fs.readFileSync(process.argv[2]),{fitTo:{mode:'width',value:2400},...(process.env.BACKGROUND?{background:process.env.BACKGROUND}:{})}).render().asPng());
