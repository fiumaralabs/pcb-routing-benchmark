import fs from 'node:fs';
import crypto from 'node:crypto';
import {spawnSync} from 'node:child_process';
const label=process.argv[2];
const py='/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3';
function run(cmd,args,name,env={}){const fd=fs.openSync(`logs/final-${name}.log`,'w');const r=spawnSync(cmd,args,{stdio:['ignore',fd,fd],env:{...process.env,...env}});fs.closeSync(fd);if(r.status!==0)throw Error(`${name} failed: ${r.status}`);console.log('Completed',name);}
run(process.execPath,['scripts/prepare-delivery.mjs',label],'delivery',{HIDE_UNPLACED_LABELS:'1',LABEL_FILE:process.env.LABEL_FILE??'attempts/nets17/labels-readable.json'});
run('kicad-cli',['pcb','drc','out/c1.kicad_pcb','--severity-all','--schematic-parity','--format','json','--output','drc.json'],'drc');
run('kicad-cli',['pcb','drc','out/c1.kicad_pcb','--severity-all','--schematic-parity','--all-track-errors','--format','json','--output','drc-all-track-errors.json'],'full-drc');
run(py,['scripts/metrics.py','out/c1.kicad_pcb','drc.json','final-metrics.json'],'metrics');
run(py,['scripts/audit.py','out/c1.kicad_pcb','out/autorouter/placement.json','audit.json'],'audit');
run(py,['scripts/check-rf-reference.py','out/c1.kicad_pcb','rf-reference.json'],'rf-reference');
run('python3',['scripts/check-placement.py',label],'keep-in',{KEEPIN_REPORT:'keep-in.json'});
run('kicad-cli',['pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o','combined.svg','out/c1.kicad_pcb'],'svg');
run(process.execPath,['scripts/render.mjs','combined.svg','combined.png'],'png');
run('kicad-cli',['pcb','render','--side','top','--width','1800','--height','1800','--quality','high','--background','opaque','--use-board-stackup-colors','--output','top3d.png','out/c1.kicad_pcb'],'render');
run('kicad-cli',['pcb','export','svg','--layers','F.Fab,F.Courtyard,F.Silkscreen,Edge.Cuts','--black-and-white','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o','assembly.svg','out/c1.kicad_pcb'],'assembly-svg');run(process.execPath,['scripts/render.mjs','assembly.svg','assembly.png'],'assembly-png');const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
fs.writeFileSync('render-manifest.json',JSON.stringify({candidate:label,board_sha256:hash('out/c1.kicad_pcb'),combined_sha256:hash('combined.png'),top3d_sha256:hash('top3d.png'),rendered_at:new Date().toISOString()},null,2));
console.log('Finalized',label,JSON.parse(fs.readFileSync('final-metrics.json')).drc_errors);
