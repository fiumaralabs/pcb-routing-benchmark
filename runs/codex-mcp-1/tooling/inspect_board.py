import json,pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
parts={}
for f in b.GetFootprints():
 p=f.GetPosition();bb=f.GetBoundingBox(False,False)
 parts[f.GetReference()]={'value':f.GetValue(),'at':[pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)],'rot':f.GetOrientationDegrees(),'bbox':[pcbnew.ToMM(bb.GetLeft()-p.x),pcbnew.ToMM(bb.GetTop()-p.y),pcbnew.ToMM(bb.GetRight()-p.x),pcbnew.ToMM(bb.GetBottom()-p.y)],'pads':[{'n':a.GetNumber(),'net':a.GetNetname(),'x':pcbnew.ToMM(a.GetPosition().x-p.x),'y':pcbnew.ToMM(a.GetPosition().y-p.y),'w':pcbnew.ToMM(a.GetSize().x),'h':pcbnew.ToMM(a.GetSize().y)} for a in f.Pads()]}
print(json.dumps(parts,indent=2))
