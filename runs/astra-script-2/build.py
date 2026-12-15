from layout import *
from pathlib import Path
import pcbnew as k,subprocess,sys,time
origin=(100,75)
def mm(x):return int(round(1e6*x))
def at(x,y):return k.VECTOR2I(mm(x+origin[0]),mm(y+origin[1]))
def v(w,h):return k.VECTOR2I(mm(w),mm(h))
def local(pt):return (round(pt.x*1.e-6-origin[0],6),round(pt.y*1.e-6-origin[1],6))
layers=[k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu]
out=Path('out/c1.kicad_pcb').resolve()
start=float(open("start").read())
def load():
    global b,fp,nets
    b=k.LoadBoard(str(Path('hardware/c1/c1.kicad_pcb').resolve()))
    fp={f.GetReference():f for f in b.GetFootprints()}
    nets={n.GetNetname().split('/')[-1]:n for n in b.GetNetsByNetcode().values()}
    assert len(fp)==78
    for f in fp.values():f.Reference().SetVisible(False)
def line(a,bp,w=.05,layer=k.Edge_Cuts):
    s=k.PCB_SHAPE(b)
    s.SetShape(k.SHAPE_T_SEGMENT);s.SetStart(at(*a));s.SetEnd(at(*bp));s.SetWidth(mm(w));s.SetLayer(layer);b.Add(s)
def edge():
    ps=[(0,0),(33,0),(33,31),(0,31),(0,0)]
    for p,q in zip(ps,ps[1:]):line(p,q)
def position(ref):
    f=fp[ref]
    x,y,a=place[ref];f.SetOrientationDegrees(a);f.SetPosition(at(x,y))
    for pad in f.Pads():
        if pad.GetNumber() and ref not in ('J1','J2','J10','J20'):
            assert math.dist(local(pad.GetPosition()),pads[ref+'.'+pad.GetNumber()][:2])<.00001
def save(path=out):
    assert k.SaveBoard(str(path),b)
def unconnected():
    b.BuildConnectivity()
    return b.GetConnectivity().GetUnconnectedCount(False)
def make():
    load();edge()
    for r in place:position(r)
    print('Initial',unconnected(),flush=True)
    save()
if __name__=="__main__":make()
