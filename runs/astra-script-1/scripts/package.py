"""Bundle only design deliverables and their supporting libraries. Test the exported copy natively."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib,json,re,subprocess,tempfile
result=json.loads(Path('result.json').read_text())
dest=Path('SOM-C1.zip')
items=[Path(name) for name in ['result.md','result.json','top3d.png','combined.png','drc.json','logs/drc-refilled.json','logs/erc.json','docs/c1/pin-map.md']]
for scope in ['out','lib','review','frames']:
 items.extend(sorted(p for p in Path(scope).rglob('*') if p.is_file() and not p.name.startswith('.') and not p.name.endswith('.lck')))
entryset={p.as_posix() for p in items}
for readme in ['result.md','out/README.md','review/README.md']:
 doc=Path(readme)
 for link in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  assert (doc.parent/link).resolve().relative_to(Path.cwd()).as_posix() in entryset,link
assert len([p for p in items if p.suffix=='.kicad_pcb'])==1
with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
 for file in items:z.write(file,file.as_posix())
stage=Path(tempfile.mkdtemp(dir='tmp',prefix='archive-proof-'))
with ZipFile(dest) as z:
 assert z.testzip()==None
 assert len(z.namelist())==len(items)
 for p in items:
  if p.parts[0] in ('lib','out'):z.extract(p.as_posix(),stage)
  elif p.name in ('result.md','result.json','drc.json','combined.png','top3d.png'): assert z.read(p.as_posix())==p.read_bytes()
pcb=stage/'out/c1.kicad_pcb'
assert hashlib.sha256(pcb.read_bytes()).hexdigest()==result['board_sha256']
assert (stage/'lib/footprints/fiumaralabs.pretty').is_dir()
assert (stage/'out/c1.kicad_pro').read_bytes()==Path('hardware/c1/c1.kicad_pro').read_bytes()
print('Archive',len(items),'files,',dest.stat().st_size,'bytes. All CRCs, links and board bytes match.',flush=True)
with open('logs/drc.log','a') as errors:
 subprocess.run(['kicad-cli','pcb','drc','--severity-all','--schematic-parity','--refill-zones','--all-track-errors','--format','json','-o','logs/archive-drc.json',str(pcb)],check=True,stderr=errors)
drc=json.loads(Path('logs/archive-drc.json').read_text())
assert not any(drc[k] for k in ['violations','unconnected_items','schematic_parity'])
print('Packaged design passes independent DRC and parity checks. SHA256 for the archived board',result['board_sha256'])
