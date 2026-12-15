import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb')
for t in b.GetTracks():
 if t.m_Uuid.AsString() in ['0c94f9d3-b589-47a6-a366-31d9fcb0d409','14515296-2789-41bc-b479-d8b05c7ffa3f','7473287e-5fe9-46d0-b9af-507aa72469b0']:
  print(t.GetNetname(), p.ToMM(t.GetWidth()),[(p.ToMM(q.x),p.ToMM(q.y)) for q in ([t.GetPosition()] if isinstance(t,p.PCB_VIA) else [t.GetStart(),t.GetEnd()])])
