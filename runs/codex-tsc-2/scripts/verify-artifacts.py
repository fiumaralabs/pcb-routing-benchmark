import json,hashlib,struct,xml.etree.ElementTree as ET
from pathlib import Path
required=['assembly.png','assembly.svg','physical-audit.json','native-copper-audit.json','rf-coplanar-check.json','remaining-violations.json','recording-manifest.json','out/c1.kicad_pcb','out/c1.kicad_pro','out/c1.kicad_sch','out/fp-lib-table','out/sym-lib-table','combined.png','top3d.png','drc.json','drc-all-track-errors.json','result.json','result.md','audit.json','rf-reference.json','keep-in.json','render-manifest.json','frames/log.jsonl']
missing=[p for p in required if not Path(p).is_file()]
assert not missing,missing
hash=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.load(open('result.json'));d=json.load(open('drc.json'));manifest=json.load(open('render-manifest.json'));frames=[json.loads(line)for line in Path('frames/log.jsonl').read_text().splitlines()]
assert manifest['board_sha256']==r['board_sha256']==hash('out/c1.kicad_pcb')
assert manifest['combined_sha256']==hash('combined.png') and manifest['top3d_sha256']==hash('top3d.png')
assert json.load(open('audit.json'))['passed'] and json.load(open('keep-in.json'))['passed']
assert json.load(open('physical-audit.json'))['passed'] and json.load(open('native-copper-audit.json'))['passed']
assert json.load(open('render-inspection.json'))['board_sha256']==r['board_sha256']
assert r['drc_errors']==sum(v['severity']=='error'for v in d['violations'])
assert r['unconnected']==len(d['unconnected_items']) and r['schematic_parity']==len(d['schematic_parity'])
assert len(r['visual_verdict'])==3
assert 150<=len(frames)<=400
assert len(list(Path('frames').glob('*.svg')))==len(frames)
for i,f in enumerate(frames):
 assert f['frame']==f'{i:04d}.svg'
 assert set(['frame','t','phase','step','placed','vias','unrouted'])<=f.keys()
 assert f['phase'] in ['place','route','pour']
 ET.parse(Path('frames')/f['frame'])
assert frames[-1]['board_sha256']==r['board_sha256']
assert r['wall_clock']['seconds']<=10800
sizes={}
for p in ['combined.png','top3d.png']:
 data=Path(p).read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n';sizes[p]=struct.unpack('>II',data[16:24])
result={'passed':True,'required_files':len(required),'frames':len(frames),'images':sizes,'board_sha256':r['board_sha256'],'drc_errors':r['drc_errors'],'unconnected':r['unconnected'],'parity':r['schematic_parity']}
Path('artifact-verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
