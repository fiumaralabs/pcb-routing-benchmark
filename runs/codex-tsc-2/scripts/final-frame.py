import json,time,subprocess,hashlib
from pathlib import Path
frames=Path('frames');log=frames/'log.jsonl';index=len(log.read_text().splitlines());name=f'{index:04d}.svg';py='/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3'
with open('logs/final-frame.log','w') as stream:
 subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(frames/name),'out/c1.kicad_pcb'],check=True,stdout=stream,stderr=stream)
 subprocess.run([py,'scripts/frame-stats.py','out/c1.kicad_pcb','frames/work/final-stats.json'],check=True,stdout=stream,stderr=stream)
entry={'frame':name,'t':round(time.time()-Path('PREP_DONE').stat().st_mtime,3),'phase':'pour','step':'final_verified_board','attempt':json.load(open('selected-candidate.json'))['candidate'],**json.load(open('frames/work/final-stats.json')),'reconstructed':False,'source_state':'final delivered board with native pours and automatic reference labels','board_sha256':hashlib.sha256(Path('out/c1.kicad_pcb').read_bytes()).hexdigest()}
with log.open('a')as f:f.write(json.dumps(entry)+'\n')
print('Final frame',name,'total',index+1)
