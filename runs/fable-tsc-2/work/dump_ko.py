"""Dump footprint rule areas (keepouts) of the input board -> keepouts.json (read-only)."""
import json, sys
import pcbnew
MM = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
out = {}
for fp in b.GetFootprints():
    pos = fp.GetPosition()
    for z in fp.Zones():
        if not z.GetIsRuleArea():
            continue
        bb = z.GetBoundingBox()
        o = z.Outline()
        pts = [[MM(o.CVertex(i).x - pos.x), MM(o.CVertex(i).y - pos.y)] for i in range(o.TotalVertices())]
        out.setdefault(fp.GetReference(), []).append(dict(
            layers=[b.GetLayerName(l) for l in z.GetLayerSet().Seq()],
            no_tracks=z.GetDoNotAllowTracks(), no_vias=z.GetDoNotAllowVias(), no_pads=z.GetDoNotAllowPads(),
            no_pour=z.GetDoNotAllowZoneFills(), no_fp=z.GetDoNotAllowFootprints(),
            bbox=[MM(bb.GetLeft() - pos.x), MM(bb.GetTop() - pos.y), MM(bb.GetRight() - pos.x), MM(bb.GetBottom() - pos.y)], pts=pts))
json.dump(out, open(sys.argv[2], "w"), indent=1)
for r, zs in out.items():
    for z in zs:
        print(r, z["layers"], "tracks", z["no_tracks"], "vias", z["no_vias"], "pads", z["no_pads"], "pour", z["no_pour"], "fp", z["no_fp"], [round(v, 3) for v in z["bbox"]], len(z["pts"]))
