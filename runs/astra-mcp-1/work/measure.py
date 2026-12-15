#!/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
import json,sys,pcbnew as k
b=k.LoadBoard('out/c1.kicad_pcb')
def mm(a):return round(a/1.e6,6)
def mp(p):return [mm(p.x),mm(p.y)]
def box(bb):return list(map(mm,(bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())))
def pads(f):
 for p in f.Pads():
  if not p.IsOnLayer(k.F_Cu) and not p.IsOnLayer(k.B_Cu): continue
  yield [p.GetNumber(),p.GetNetname(),*mp(p.GetPosition()),*box(p.GetBoundingBox()),p.GetShape(),p.IsOnLayer(k.F_Cu),p.IsOnLayer(k.B_Cu),mm(p.GetDrillSize().x),mm(p.GetRoundRectCornerRadius())]
data={}
for f in b.GetFootprints():
 data[f.GetReference()]={'p':mp(f.GetPosition()),'a':f.GetOrientationDegrees(),'v':f.GetValue(),'bb':box(f.GetBoundingBox(False,False)),'pads':list(pads(f)),'ref':f.Reference().IsVisible(),'layer':f.GetLayerName(),'ct':[box(g.GetBoundingBox()) for g in f.GraphicalItems() if g.GetLayer()==k.F_CrtYd]}
tracks=[]
for t in b.GetTracks():
 tracks.append([t.GetNetname(),t.GetLayerName(),*mp(t.GetStart()),*mp(t.GetEnd()),mm(t.GetWidth()),mm(t.GetDrillValue()) if isinstance(t,k.PCB_VIA) else 0])
json.dump([data,tracks],open(sys.argv[1] if len(sys.argv)>1 else 'work/measured.json','w'))
json.dump([t.m_Uuid.AsString() for t in b.GetTracks()],open("work/tmp/ids.json","w"))
