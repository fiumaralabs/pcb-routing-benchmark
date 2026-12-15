import pcbnew as p,json,sys
b=p.LoadBoard(sys.argv[1]);out=[]
for t in b.GetTracks():
 q=t.GetPosition()
 if isinstance(t,p.PCB_VIA):
  out.append({'id':t.m_Uuid.AsString(),'net':t.GetNetname(),'via':[p.ToMM(q.x),p.ToMM(q.y)],'size':p.ToMM(t.GetWidth()),'drill':p.ToMM(t.GetDrillValue())})
 else:
  a=t.GetStart();e=t.GetEnd();out.append({'id':t.m_Uuid.AsString(),'net':t.GetNetname(),'layer':b.GetLayerName(t.GetLayer()),'start':[p.ToMM(a.x),p.ToMM(a.y)],'end':[p.ToMM(e.x),p.ToMM(e.y)],'width':p.ToMM(t.GetWidth()),'length':p.ToMM(t.GetLength())})
print(json.dumps(out,indent=2))
