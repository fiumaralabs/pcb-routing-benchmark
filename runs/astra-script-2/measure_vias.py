"""Audit maximum outside pad outlines on both faces against via barrels and annuli."""
from build import k,out,local,Path,json
import csv
b=k.LoadBoard(str(out))
vias=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
pp=[(p.GetEffectivePolygon(l,k.ERROR_OUTSIDE),r.GetReference()+'.'+p.GetNumber(),p.GetSolderMaskExpansion(m),p.GetPosition()) for r in b.GetFootprints() for p in r.Pads() for l,m in [(k.F_Cu,k.F_Mask),(k.B_Cu,k.B_Mask)] if p.IsOnLayer(l) and p.IsOnLayer(m)]
records=[]
for via in vias:
    p=via.GetPosition()
    d,name=min((poly.Distance(p)-s,name) for poly,name,s,pt in pp)
    assert via.IsTented(k.F_Mask) and via.IsTented(k.B_Mask)
    vip=via.GetCappingMode()==k.CAPPING_MODE_CAPPED
    assert (not vip and d>via.GetWidth(k.F_Cu)/2) or (vip and d<=0 and name=='U5.49' and via.GetFillingMode()==k.FILLING_MODE_FILLED)
    records.append(dict(net=via.GetNetname(),board_x_mm=p.x/1e6,board_y_mm=p.y/1e6,module_x_mm=local(p)[0],module_y_mm=local(p)[1],
       diameter_mm=via.GetWidth(k.F_Cu)/1e6,drill_mm=via.GetDrillValue()/1e6,
       filled_and_capped=vip,nearest_mask_pad=name,
       hole_to_opening_mm='' if vip else round((d-via.GetDrillValue()/2)/1e6,6),annulus_to_opening_mm='' if vip else round((d-via.GetWidth(k.F_Cu)/2)/1e6,6)))
records.sort(key=lambda r:(not r['filled_and_capped'],r['module_y_mm'],r['module_x_mm']))
with Path('review/vias.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=records[0].keys());w.writeheader();w.writerows(records)
print('through',len(records),'VIP',sum(v['filled_and_capped'] for v in records),'other drill to opening, min mm',min(v['hole_to_opening_mm'] for v in records if not v['filled_and_capped']))
