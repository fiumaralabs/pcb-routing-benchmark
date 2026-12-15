from common import *
b=p.LoadBoard(str(ROOT/'out/c1.kicad_pcb'))
for d in b.Drawings():
 if isinstance(d,p.PCB_TEXT) and d.GetText()=='LTE':d.SetPosition(v(3.35,25.9))
fixed={'GND','VIN','VDD_HOST_1V8','/Power/U1_SW'}
fixed.update('/Host and flash/'+n for n in ['HOST_XC1','HOST_XC2','HOST_XL1','HOST_XL2','HOST_DECA','HOST_DECD','HOST_DCC'])
pads=[a for f in b.GetFootprints() for a in f.Pads() if a.IsOnLayer(p.F_Cu) and a.GetNumber()]
for t in b.GetTracks():
 lock=t.GetNetname() in fixed or 'RF50' in t.GetNetClassName()
 if isinstance(t,p.PCB_VIA) and any(a.GetBoundingBox().Contains(t.GetPosition()) for a in pads):lock=True
 t.SetLocked(lock)
frame(b,'route','Final markings and routing review')
save(b,'checkpoints/preopt.kicad_pcb')
for z in list(b.Zones()):
 if z.GetLayer() in [p.F_Cu,p.B_Cu]:b.Delete(z)
assert p.ExportSpecctraDSN(b,str(ROOT/'checkpoints/route.dsn'))
b=p.LoadBoard(str(ROOT/'checkpoints/preopt.kicad_pcb'))
for t in list(b.GetTracks()):
 if not t.IsLocked():b.Delete(t)
save(b,'checkpoints/opt-base.kicad_pcb')
