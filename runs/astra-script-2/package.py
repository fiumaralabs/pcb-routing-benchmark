"""Bundle just the submission and its referenced project, review and recording files."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib, json, os, re, struct
from xml.etree import ElementTree
root=Path.cwd()
archive=root/'c1-project.zip'
base=[Path(p) for p in ('result.md','result.json','drc.json','combined.png','top3d.png','docs/c1/pin-map.md')]
for name in ['out','lib','review','frames']:
    base.extend(sorted(p for p in Path(name).rglob('*') if p.is_file() and not p.name.startswith('.') and p.suffix not in ('.kicad_prl','.lck')))
paths={str(p) for p in base}
for doc in ['result.md','review/process.md','out/README.md']:
    for link in re.findall(r'\]\(([^)]+)\)',Path(doc).read_text()):
        clean=os.path.normpath(Path(doc).parent/link)
        assert clean in paths or any(p.startswith(clean+'/') for p in paths),clean
assert len(list(Path('frames').glob('*.svg')))==219
assert sum(s.endswith('.kicad_pcb') for s in paths)==1
assert all(f'frames/{n:04}.svg' in paths for n in range(1,220))
for name in ['out/c1.kicad_pro','out/c1.kicad_sch','out/c1.kicad_pcb','lib/footprints/fiumaralabs.pretty/SOM_C1_CarrierPads_56.kicad_mod','lib/symbols/fiumaralabs.kicad_sym']:
    assert name in paths,name
for model in re.findall(r'\(model "\$\{KIPRJMOD\}/([^"]+)"',Path('out/c1.kicad_pcb').read_text()):
    assert 'out/'+model in paths
result=json.loads(Path('result.json').read_text())
assert len(result['visual_verdict'])==3 and all(s in Path('result.md').read_text() for s in result['visual_verdict'])
assert result['wall_clock_seconds']<10800 and result['rf_vias']==result['unconnected']==result['violations']==result['schematic_parity']==0
for image,wh in result['images'].items():
    raw=Path(image).read_bytes()
    assert raw[:8]==b'\x89PNG\r\n\x1a\n' and tuple(wh)==struct.unpack('>II',raw[16:24]) and raw[-8:-4]==b'IEND'
for path in Path('review').glob('*.svg'):ElementTree.parse(path)
with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
    for p in base:z.write(p,p.as_posix())
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert paths==set(z.namelist())
    for p in base:assert p.read_bytes()==z.read(p.as_posix()),p
    assert hashlib.sha256(z.read('out/c1.kicad_pcb')).hexdigest()==result['board_sha256']
print('Verified',len(base),'files, including all renders, library paths, report links and the complete recording.',archive.stat().st_size,'bytes')
