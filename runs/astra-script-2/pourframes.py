import os,sys,shutil,json
from pathlib import Path
import build as B, copper, silk
from layout import *
from capture import snap
def main():
    shutil.copyfile('work/routed.kicad_pcb',B.out)
    B.b=B.k.LoadBoard(str(B.out))
    B.fp={f.GetReference():f for f in B.b.GetFootprints()}
    B.nets={n.GetNetname().split('/')[-1]:n for n in B.b.GetNetsByNetcode().values()}
    assert len(B.fp)==78
    assert len(B.b.Zones())==0
    silk.assembly()
    silk.front()
    snap('Silkscreen and assembly designators','place')
    shutil.copyfile(B.out,'work/labeled-traces.kicad_pcb')
    zones=[]
    def defer(label,net,z,points,**kw):
        zones.append((z,(label,net,z,points),kw))
    orig=copper.zone
    copper.zone=defer
    copper.pours()
    copper.zone=orig
    for name,pick in [
        ('VIN and 1V8 local copper',lambda z,a,k:z==0 and a[1]!='GND'),
        ('In2 power distribution',lambda z,a,k:z==2),
        ('In1 and In4 return planes',lambda z,a,k:z in (1,4)),
        ('Inner signals and bottom thermal lands',lambda z,a,k:z in (3,5)),
        ('Front coplanar ground and final refill',lambda z,a,k:z==0 and a[1]=='GND')]:
        for z,a,k in zones:
            if pick(z,a,k):orig(*a,**k)
        snap(name,'pour',run_drc=True)
        assert Path('out/c1.kicad_pro').read_bytes()==Path('hardware/c1/c1.kicad_pro').read_bytes()
    report=json.load(open('work/frame-drc.json'))
    assert not any(report[k] for k in ['violations','unconnected_items','schematic_parity'])
    shutil.copyfile('work/frame-drc.json','work/final-fill.json')
if __name__=='__main__':main()
