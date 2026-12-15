import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb')
for t in list(b.GetTracks()):
 if isinstance(t,p.PCB_VIA) and t.GetNetname()=='/Host and flash/FLASH_CS' and abs(p.ToMM(t.GetPosition().x)-12.95)<.01:
  old=t.GetPosition();t.SetPosition(p.VECTOR2I(p.FromMM(12.95),p.FromMM(23.76)));q=p.PCB_TRACK(b);q.SetStart(old);q.SetEnd(t.GetPosition());q.SetWidth(p.FromMM(.1));q.SetLayer(p.F_Cu);q.SetNetCode(t.GetNetCode());q.SetLocked(True);b.Add(q)
 elif not isinstance(t,p.PCB_VIA) and t.GetLength()<100:b.Delete(t)
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b)
