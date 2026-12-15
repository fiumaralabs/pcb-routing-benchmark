import zipfile, json, hashlib, re, struct, os
from pathlib import Path
from collections import Counter
r=json.loads(Path('result.json').read_text())
d=json.loads(Path('drc.json').read_text())
assert len(d['violations'])==len(d['unconnected_items'])==len(d['schematic_parity'])==0
names=['result.md','result.json','verification.json','drc.json','assembly.svg','assembly.png','combined.png','combined.svg','top3d.png','solution.json','solution.pours.json','work/README.md']
files=[Path(n) for n in names]+[p for folder in ('out','lib','frames') for p in sorted(Path(folder).rglob('*')) if p.is_file() and not p.name.startswith('.')]
assert all(p.is_file() and p.stat().st_size>0 for p in files)
for image in ['combined.png','top3d.png','assembly.png']:
    data=Path(image).read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    w,h=struct.unpack('>II',data[16:24])
    print(image,w,h)
for link in re.findall(r'\]\(([^)]+)\)',Path('result.md').read_text()):
    assert Path(link) in files
artifact='SOM-C1.zip'
with zipfile.ZipFile(artifact,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for p in files:z.write(p,str(p))
with zipfile.ZipFile(artifact) as z:
    assert z.testzip() is None
    assert hashlib.sha256(z.read('out/c1.kicad_pcb')).hexdigest()==r['board_sha256']
    assert len([n for n in z.namelist() if n.startswith('frames/') and n.endswith('.svg')])==352
    assert all(z.read(str(p))==p.read_bytes() for p in files)
    print('Archive verified',len(files),'files',Path(artifact).stat().st_size,'bytes')
