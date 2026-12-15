import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1]);out=[]
for f in b.GetFootprints():
 t=f.Reference();t.SetTextAngle(pcbnew.EDA_ANGLE(0,pcbnew.DEGREES_T));t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(.6),pcbnew.FromMM(.6)));t.SetTextThickness(pcbnew.FromMM(.1));bb=t.GetBoundingBox()
 out.append({'ref':f.GetReference(),'width':pcbnew.ToMM(bb.GetWidth()),'height':pcbnew.ToMM(bb.GetHeight()),'font_mm':.6,'thickness_mm':.1})
open(sys.argv[2],'w').write(json.dumps(out))
