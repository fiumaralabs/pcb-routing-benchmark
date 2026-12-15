"""Bundle the review project, portable library, proofs, replay inputs, and frames."""
from zipfile import ZipFile,ZIP_DEFLATED
import json,hashlib,subprocess,shutil,os
from pathlib import Path
src=Path.cwd()
os.environ['TMPDIR']=str(src/'tmp')
items=['result.md','result.json','top3d.png','combined.png','drc.json','metrics.json','solver-check.json','replay-check.json','recording-check.json','decoupling.csv','via-review.csv','tscircuit.json','packing.json','design.json','prep-drc.json','kp','check']
trees=['code','out','hardware/c1','hardware/lib','docs/c1','frames']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads(Path('result.json').read_text())
for p,s in r['files'].items():assert sha(p)==s
def valid(p):return p.is_file() and not p.name.startswith('.') and not p.is_symlink() and '__pycache__' not in p.parts
with ZipFile('submission.zip','w',compression=ZIP_DEFLATED,compresslevel=6) as z:
   for file in items:z.write(file)
   for tree in trees:
      for p in sorted(Path(tree).rglob('*')):
         if valid(p):z.write(p)
   for p in sorted(Path('hardware/lib').rglob('*')):
      if valid(p):z.write(p,Path('lib')/p.relative_to('hardware/lib'))
   for folder in ('tmp/','logs/'):z.writestr(folder,'')
check=Path('tmp/package-check')
check.mkdir(exist_ok=True)
with ZipFile('submission.zip') as z:
   assert z.testzip() is None
   assert len([n for n in z.namelist() if n.startswith('frames/') and n.endswith('.svg')])==293
   for name in z.namelist():
      if name.startswith(('lib/','out/')):z.extract(name,check)
   print(len(z.namelist()),'archive entries')
assert sha(check/'out/c1.kicad_pcb')==sha('out/c1.kicad_pcb')
assert (check/'lib/footprints/fiumaralabs.pretty').is_dir() and (check/'lib/symbols/fiumaralabs.kicad_sym').is_file()
with open('logs/archive-drc.log','w') as err:
   subprocess.run(['kicad-cli','pcb','drc','--severity-all','--schematic-parity','--format','json','-o',check/'drc.json',check/'out/c1.kicad_pcb'],check=True,stderr=err)
d=json.loads((check/'drc.json').read_text())
assert not any(d[k] for k in ['violations','unconnected_items','schematic_parity'])
print('Packaged PCB verified',Path('submission.zip').stat().st_size,'bytes',sha('submission.zip'))
