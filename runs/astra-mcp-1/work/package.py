from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
import json,re
targets=['result.md','result.json','drc.json','logs/drc-refill.json','logs/final-board.sha256','decoupling.csv','combined.png','combined.svg','top3d.png','docs/c1/pin-map.md']
for directory in ['out','lib','frames']:
 targets.extend(str(p) for p in sorted(Path(directory).rglob('*')) if p.is_file() and all(not part.startswith('.') for part in p.parts))
for src in ['out/README.md','result.md']:
 p=Path(src)
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  rel=(p.parent/link).resolve().relative_to(Path.cwd())
  assert str(rel) in targets or rel.is_dir(),link
with ZipFile('c1-layout.zip','w',compression=ZIP_DEFLATED,compresslevel=6) as z:
 for name in targets:z.write(name)
with ZipFile('c1-layout.zip','r') as z:
 assert z.testzip() is None
 r=json.loads(z.read('result.json'))
 assert len(r['visual_verdict'])==3 and r['wall_clock_seconds']<10800
 assert sha256(z.read('out/c1.kicad_pcb')).hexdigest()==r['sha256']
 assert len([n for n in z.namelist() if n.startswith('frames/') and n.endswith('.svg')])==r['frames']==260
 assert z.read('drc.json')==Path('drc.json').read_bytes() and z.read('out/c1.kicad_pro')==Path('hardware/c1/c1.kicad_pro').read_bytes()
 for name in ['out/c1.kicad_pcb','out/c1.kicad_sch','out/c1.kicad_pro','out/host.kicad_sch','lib/symbols/fiumaralabs.kicad_sym','out/models/Hirose_U.FL-R-SMT-1.wrl','lib/footprints/fiumaralabs.pretty/SOM_C1_CarrierPads_56.kicad_mod']:
  assert len(z.read(name))>50
 print('Verified archive contents, hash and CRC',len(z.namelist()),'files',Path('c1-layout.zip').stat().st_size,'bytes')
 print('Elapsed through report',r['wall_clock_seconds'],'seconds')
