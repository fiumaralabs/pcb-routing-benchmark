exec(open('scripts/preroute.py').read().split("conn('J1'")[0])
for t in list(b.GetTracks()):
 if not isinstance(t,p.PCB_VIA) and t.GetNetname()=='/GNSS/GNSS_ANT':b.Delete(t)
 if isinstance(t,p.PCB_VIA) and any(t.GetPosition()==z.GetPosition() for r in ['J1','J2','J10'] for z in fs[r].Pads() if z.GetNetname()=='GND'):b.Delete(t)
conn('U10','B9','J10','1',[[29.9,6.4],[29.2,7.1]])
for x,y in [(1.1,1.025),(1.1,3.975),(25.325,11.7),(28.275,11.7),(27.725,10.6),(30.675,10.6)]:
 t=p.PCB_VIA(b);t.SetPosition(v(x,y));t.SetWidth(p.FromMM(.3));t.SetDrill(p.FromMM(.15));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(b.FindNet('GND').GetNetCode());b.Add(t)
p.ZONE_FILLER(b).Fill(b.Zones());save('Connector keepout clearance corrections');p.ExportSpecctraDSN(b,'out/c1.dsn')
