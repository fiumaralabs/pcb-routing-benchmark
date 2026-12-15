import re, json, csv, hashlib, subprocess, xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
import struct
f=Path('frames')
allframes=sorted(f.glob('*.svg'))
entries=[json.loads(line) for line in (f/'log.jsonl').read_text().splitlines()]
assert len(entries)==len(allframes)
last_time=0
for i,(frame,row) in enumerate(zip(allframes,entries),1):
 assert row['frame']==i and frame.name==f'{i:04d}.svg'
 assert row['t']>last_time and 'step' in row and row['phase'] in ['place','route','pour'] and 0<row['placed']<=78 and row['unrouted']>=0
 assert row.get('reconstructed',False)==(i>35)
 last_time=row['t']
 root=ET.parse(frame).getroot()
 assert root.tag.endswith('svg') and len(root)>3
assert entries[0]['unrouted']==315 and entries[-1]['unrouted']==0 and entries[-1]['vias']==160
print('Valid contiguous SVG files',len(entries),Counter(r['phase'] for r in entries),'reconstructed',sum(bool(r.get('reconstructed')) for r in entries))
for p in ['combined.png','top3d.png','review/all-options.png']:
 b=Path(p).read_bytes()
 assert b[:8]==b'\x89PNG\r\n\x1a\n' and b[-8:-4]==b'IEND'
 print(p,struct.unpack('>II',b[16:24]))
g=json.loads(Path('review/geometry.json').read_text())
assert hashlib.sha256(Path('out/c1.kicad_pcb').read_bytes()).hexdigest()==g['board_sha256']
s=Path('review/report.html').read_text()
payload=json.loads(s.split('globalThis.RATEMYPCB_PAYLOAD=',1)[1].split(';</script>',1)[0])
bom=payload['report']['bom']
raw=list(csv.DictReader(open('out/c1-bom.csv')))
assert len(bom['lines'])==len(raw)==78
for r,v in zip(raw,bom['lines']):
 assert [r['Reference']]==v['references'] and v['quantity']==1 and r['Value']==v['value'] and r['Footprint']==v['footprint'] and v['mpn']==(r['MPN'] or None)
 assert all(v[f]['status']=='not-checked' for f in ['lifecycle','sourceability','pricing','alternatives'])
# Exercise the generated report's BOM renderer with local, in-memory table elements.
js=s[s.index('function normalizedStatus('):s.index('function renderLayers(')]
code="""
const assert = require("node:assert/strict");
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.parentElement={};this.dataset={};this.textContent=''}
 append(...els){this.children.push(...els)}
 replaceChildren(...els){this.children=els}
}
const document={createElement:tag=>new Element(tag)}, nodes={}, $=key=>nodes[key]??=new Element('div');
""" + js+"""
const raw=JSON.parse(require('node:fs').readFileSync(0,'utf-8'));
renderBom({bom:raw});
const rows=$('#bom-rows').children;
assert.equal(rows.length,78);
for(const [i,row] of rows.entries()){
 assert.equal(row.children.length,8);
 assert.equal(row.children[0].children[0].textContent, raw.lines[i].references[0]);
 for(const index of [2,3,4,5,6]){
  assert.equal(row.children[index].children.find(el=>el.tag==='strong').textContent.toLowerCase(),'not checked')
 }
}
console.log('HTML BOM',rows.length,'rows, all references matched and all 390 unverified supply cells explicitly marked not checked');
"""
Path('tmp/table-check.cjs').write_text(code)
subprocess.run(['node','tmp/table-check.cjs'],input=json.dumps(bom),text=True,check=True)
print('KiCad board SHA256',g['board_sha256'])
