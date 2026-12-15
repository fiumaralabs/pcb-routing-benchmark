from build import *
b=k.LoadBoard(str(out))
vias=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
pp=[(p.GetEffectivePolygon(l,k.ERROR_OUTSIDE),r.GetReference()+'.'+p.GetNumber(),p.GetSolderMaskExpansion(m),p.GetPosition()) for r in b.GetFootprints() for p in r.Pads() for l,m in [(k.F_Cu,k.F_Mask),(k.B_Cu,k.B_Mask)] if p.IsOnLayer(l) and p.IsOnLayer(m)]
print('pads',len(pp))
gap=[]
for via in vias:
    p=via.GetPosition()
    near=[(poly.Distance(p)-s,name) for poly,name,s,pt in pp if max(abs(p.x-pt.x),abs(p.y-pt.y))<6400000]
    d,name=min(near)
    gap.append((round((d-via.GetWidth(k.F_Cu)/2)/1e6,6),round((d-via.GetDrillValue()/2)/1e6,6),name,local(p),via.GetNetname()))
print(sorted(gap)[:16])
print(collections.Counter((t.IsTented(k.F_Mask),t.IsTented(k.B_Mask)) for t in vias))
