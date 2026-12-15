from pathlib import Path
import zipfile,json,hashlib
files=['result.json','result.md','drc.json','drc-all-track-errors.json','combined.png','top3d.png','assembly.svg','assembly.png','audit.json','physical-audit.json','native-copper-audit.json','keep-in.json','rf-reference.json','rf-coplanar-check.json','remaining-violations.json','remaining-violations.csv','tool-versions.json','provenance.json','artifact-verification.json','render-manifest.json','render-inspection.json','recording-manifest.json','recording-archive-manifest.json','candidate-summary.json','solver-failures.json','input-preservation.json']
with zipfile.ZipFile('c1-deliverables.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for p in Path('out').rglob('*'):
  if p.is_file()and p.suffix not in ['.kicad_prl','.lck']:z.write(p,str(p))
 for name in files:z.write(name,name)
 z.writestr('README.txt','Automatic tscircuit contest output. Not fabrication-ready: see result.md and drc.json. Open out/c1.kicad_pro in KiCad 10. Standard KiCad libraries/models are expected; supplied custom libraries and models are included. The full SVG recording is retained separately in the workspace frames/ directory.\n')
with zipfile.ZipFile('c1-deliverables.zip')as z:assert z.testzip()is None;count=len(z.namelist())
info={'file':'c1-deliverables.zip','files':count,'bytes':Path('c1-deliverables.zip').stat().st_size,'sha256':hashlib.sha256(Path('c1-deliverables.zip').read_bytes()).hexdigest(),'recording_directory':'frames/','recording_in_archive':False}
Path('archive-manifest.json').write_text(json.dumps(info,indent=2));print(json.dumps(info))
