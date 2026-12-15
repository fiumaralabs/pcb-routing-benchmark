import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1]);out=[]
for f in b.GetFootprints():
 t=f.Reference();bb=t.GetBoundingBox();out.append({'id':'old_label_'+f.GetReference(),'ref':f.GetReference(),'x':pcbnew.ToMM(bb.GetCenter().x)-50,'y':50-pcbnew.ToMM(bb.GetCenter().y),'w':pcbnew.ToMM(bb.GetWidth()),'h':pcbnew.ToMM(bb.GetHeight())})
for f in b.GetFootprints():
 for i,g in enumerate(f.GraphicalItems()):
  if g.GetLayer()==pcbnew.F_SilkS:
   bb=g.GetBoundingBox();out.append({'id':'silk_'+f.GetReference()+'_'+str(i),'x':pcbnew.ToMM(bb.GetCenter().x)-50,'y':50-pcbnew.ToMM(bb.GetCenter().y),'w':pcbnew.ToMM(bb.GetWidth())+.22,'h':pcbnew.ToMM(bb.GetHeight())+.22})
for i,t in enumerate(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA):out.append({'id':'via_'+str(i),'x':pcbnew.ToMM(t.GetPosition().x)-50,'y':50-pcbnew.ToMM(t.GetPosition().y),'w':pcbnew.ToMM(t.GetWidth())+.3,'h':pcbnew.ToMM(t.GetWidth())+.3})
open(sys.argv[2],'w').write(json.dumps(out))
