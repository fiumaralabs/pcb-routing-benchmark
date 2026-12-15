import pcbnew,json,sys,os
from pathlib import Path
b=pcbnew.LoadBoard(sys.argv[1]);labels=json.load(open(sys.argv[2]));fps={f.GetReference():f for f in b.GetFootprints()}
if os.environ.get('HIDE_UNPLACED_LABELS'):
 native={p['componentId']:p for p in json.load(open(os.environ['NATIVE_PLACEMENT']))} if os.environ.get('NATIVE_PLACEMENT') else {}
 for ref,f in fps.items():
  if ref=='J20':continue
  t=f.Reference()
  if ref in native:
   p=native[ref];t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(50+p['center']['x']),pcbnew.FromMM(50-p['center']['y'])));t.SetTextAngle(pcbnew.EDA_ANGLE(p.get('ccwRotationDegrees',p.get('ccwRotationOffset',0)),pcbnew.DEGREES_T));t.SetLayer(pcbnew.F_Fab);t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(.6),pcbnew.FromMM(.6)));t.SetTextThickness(pcbnew.FromMM(.1));t.SetVisible(True)
  else:t.SetVisible(False)
for p in labels:
 t=fps[p['componentId']].Reference();t.SetLayer(pcbnew.F_SilkS);t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(50+p['center']['x']),pcbnew.FromMM(50-p['center']['y'])));t.SetTextAngle(pcbnew.EDA_ANGLE(p['ccwRotationOffset'],pcbnew.DEGREES_T));t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(p['font_mm']),pcbnew.FromMM(p['font_mm'])));t.SetTextThickness(pcbnew.FromMM(p['thickness_mm']));t.SetVisible(True)
pcbnew.SaveBoard(sys.argv[3],b);Path(sys.argv[3]).with_suffix('.kicad_pro').write_bytes(Path('hardware/c1/c1.kicad_pro').read_bytes())
print('Imported automatic labels',len(labels))
