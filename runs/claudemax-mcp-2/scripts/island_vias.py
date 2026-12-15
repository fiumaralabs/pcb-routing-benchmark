# read-only: for F.Cu GND fill islands lacking any GND via/TH pad, propose a legal via spot fully inside the island
import chklib, pcbnew
from chklib import *
MM = 1e6
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND"]
thp = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == "GND" and p.GetDrillSize().x > 0]
ALL = list(chklib.items)
for z in b.Zones():
    if z.GetNetname() != "GND" or b.GetLayerName(z.GetFirstLayer()) != "F.Cu": continue
    fp = z.GetFilledPolysList(pcbnew.F_Cu)
    for i in range(fp.OutlineCount()):
        ol = fp.Outline(i); bb = ol.BBox()
        x0, y0, x1, y1 = bb.GetLeft()/MM, bb.GetTop()/MM, bb.GetRight()/MM, bb.GetBottom()/MM
        has = any(ol.PointInside(v.GetPosition()) for v in vias) or any(bb.Contains(p.GetPosition()) for p in thp)
        if has: continue
        chklib.items[:] = [it for it in ALL if abs(it[2][0] - (x0+x1)/2) < (x1-x0)/2 + 2 and abs(it[2][1] - (y0+y1)/2) < (y1-y0)/2 + 2]
        found = None
        y = y0
        while y <= y1 and not found:
            x = x0
            while x <= x1:
                pts = [pcbnew.VECTOR2I(int((x+dx)*MM), int((y+dy)*MM)) for dx, dy in ((0,0),(0.16,0),(-0.16,0),(0,0.16),(0,-0.16))]
                if all(ol.PointInside(p) for p in pts) and not check("via", set(CU), (x, y), "GND", 0.15):
                    found = (round(x, 2), round(y, 2)); break
                x += 0.05
            y += 0.05
        print("island x[%.2f,%.2f] y[%.2f,%.2f] -> %s" % (x0, x1, y0, y1, found))
        chklib.items[:] = ALL
