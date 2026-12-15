# dump footprint rule areas (keepouts) of the input board, footprint-relative mm (KiCad y down)
import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1])
out = {}
for fp in b.GetFootprints():
    for z in fp.Zones():
        o = z.Outline().Outline(0)
        p = fp.GetPosition()
        out.setdefault(fp.GetReference(), []).append({
            "layers": [b.GetLayerName(l) for l in z.GetLayerSet().Seq()], "isRuleArea": z.GetIsRuleArea(),
            "noTracks": z.GetDoNotAllowTracks(), "noVias": z.GetDoNotAllowVias(), "noPads": z.GetDoNotAllowPads(),
            "noPour": z.GetDoNotAllowZoneFills(), "noFp": z.GetDoNotAllowFootprints(), "name": z.GetZoneName(),
            "pts": [[round(pcbnew.ToMM(o.CPoint(i).x - p.x), 4), round(pcbnew.ToMM(o.CPoint(i).y - p.y), 4)] for i in range(o.PointCount())]})
print("board-level zones:", len(b.Zones()) - sum(len(v) for v in out.values()))
json.dump(out, open(sys.argv[2], "w"), indent=0)
for r, zs in out.items():
    for z in zs: print(r, z["name"], z["layers"], "T" if z["noTracks"] else "-", "V" if z["noVias"] else "-", "P" if z["noPads"] else "-", "Z" if z["noPour"] else "-", "F" if z["noFp"] else "-", z["pts"])
