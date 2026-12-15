from pathlib import Path
import zipfile,hashlib,json,re,struct
def files():
 for dirpath,rel in [('out','out'),('hardware/lib','lib'),('inspect','inspect'),('frames','frames')]:
  for f in sorted(Path(dirpath).rglob('*')):
   if f.is_file() and not any(p.startswith('.') for p in f.parts):yield f,Path(rel)/f.relative_to(dirpath)
 for f in ('combined.png','top3d.png','drc.json','result.json','result.md','docs/c1/pin-map.md'):
  yield Path(f),Path(f)
paths=list(files())
archive=Path('som-c1.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for src,dst in paths:z.write(src,str(dst))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 result=json.loads(z.read('result.json'))
 assert hashlib.sha256(z.read('out/c1.kicad_pcb')).hexdigest()==result['sha256']
 assert len([n for n in z.namelist() if n.startswith('frames/') and n.endswith('.svg')])==result['frames']
 assert 'lib/symbols/fiumaralabs.kicad_sym' in z.namelist()
 assert any(n.startswith('lib/footprints/fiumaralabs.pretty/') for n in z.namelist())
 for link in re.findall(r'\]\(([^)]+)\)',z.read('result.md').decode()):assert link in z.namelist(),link
 for pic in ('top3d.png','combined.png'):
  dat=z.read(pic)
  assert dat.startswith(b'\x89PNG')
  print(pic,struct.unpack('>II',dat[16:24]))
 print('Validated',len(paths),'files',archive,archive.stat().st_size,'bytes')
