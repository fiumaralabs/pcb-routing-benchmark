import json
from pathlib import Path
rows=[];fail=[]
for p in Path('attempts').glob('*/eval/metrics.json'):
 try:
  m=json.loads(p.read_text());f=p.parent/'drc-all-track-errors.json';full=json.loads(f.read_text()) if f.exists() else None
  rows.append({'candidate':p.parent.parent.name,'errors':m['drc_errors'],'unconnected':m['unconnected'],'parity':m['schematic_parity'],'full_errors':sum(v['severity']=='error'for v in full['violations']) if full else None,'vias':m['vias'],'track_length_mm':m['track_length_mm']})
 except Exception:pass
for p in [*Path('attempts').glob('*/**/*status.json'),*Path('attempts').glob('*/interrupted.json')]:
 try:
  s=json.loads(p.read_text())
  if s.get('failed') or s.get('error') or s.get('reason'):fail.append({'file':str(p),'status':s})
 except Exception:pass
Path('candidate-summary.json').write_text(json.dumps(sorted(rows,key=lambda r:(r['unconnected'],r['parity'],r['errors'],r['vias'])),indent=2))
Path('solver-failures.json').write_text(json.dumps(fail,indent=2));print(len(rows),'evaluated candidates',len(fail),'recorded failed solver runs')
