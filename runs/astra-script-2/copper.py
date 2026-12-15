import build as B
from build import k,v,at,mm,layers
from layout import *
def add(items):
    for n,z,w,ps in items:
        if z<0:
            t=k.PCB_VIA(B.b)
            t.SetViaType(k.VIATYPE_THROUGH)
            if n=="GND":t.SetIsFree(True)
            t.SetLayerPair(k.F_Cu,k.B_Cu)
            t.SetPosition(at(*ps[0]))
            t.SetWidth(mm(w))
            t.SetDrill(mm(w/2))
            if z==-2:
                t.SetFillingMode(k.FILLING_MODE_FILLED);t.SetCappingMode(k.CAPPING_MODE_CAPPED)
            t.SetNet(B.nets[n])
            B.b.Add(t)
        else:
            for a,c in zip(ps,ps[1:]):
                t=k.PCB_TRACK(B.b);t.SetStart(at(*a));t.SetEnd(at(*c))
                t.SetLayer(layers[z]);t.SetWidth(mm(w));t.SetNet(B.nets[n])
                B.b.Add(t)
def zone(name,net,layer,points,priority=0,gap=.125,minimum=.12):
    t=k.ZONE(B.b)
    t.SetLayer(layers[layer])
    t.SetNet(B.nets[net])
    t.SetZoneName(name)
    t.SetLocalClearance(mm(gap))
    t.SetMinThickness(mm(minimum))
    t.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS)
    t.SetPadConnection(k.ZONE_CONNECTION_FULL)
    t.SetAssignedPriority(priority)
    poly=k.VECTOR_VECTOR2I()
    for x,y in points:poly.push_back(at(x,y))
    t.AddPolygon(poly)
    B.b.Add(t)
    return t
def pours():
    from power import distribution
    distribution(zone)
    rim=[(0,0),(33,0),(33,31),(0,31)]
    for z,label,gap in [(1,'L2 · continuous RF reference',.13),(4,'L5 · return plane',.13),(3,'L4 · signal return',.125),(5,'L6 · ground and thermal lands',.125),(0,'L1 · coplanar ground',.12)]:
        zone(label,'GND',z,rim,gap=gap,minimum=.10 if z==0 else .13)
def build():
    import sys
    B.load();B.edge()
    for r in place:B.position(r)
    import wiring
    steps=wiring.fixed()
    json.dump(steps,open("work/fixed.json","w"))
    if 'more' in sys.argv:steps+=json.load(open("work/more.json"))
    if 'stitch' in sys.argv:steps+=json.load(open('work/stitch.json'))
    for s in steps:add(s['items'])
    if 'dry' not in sys.argv:pours()
    if 'silk' in sys.argv:
        import silk
        silk.assembly();silk.front()
    B.save()
if __name__=='__main__':build()
