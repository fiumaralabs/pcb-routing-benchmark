"""Convert the tscircuit result (circuit-json-to-kicad export) onto the input board.

Only transfers what tscircuit produced: footprint position/rotation, tracks, vias, zones
and the Edge.Cuts outline. Footprints, pads and nets stay the input board's own.
Usage: import_tsc.py <input.kicad_pcb> <tsc_export.kicad_pcb> <netmap.json> <out.kicad_pcb>
"""
import json
import sys

import pcbnew

src_path, tsc_path, netmap_path, out_path = sys.argv[1:5]
board = pcbnew.LoadBoard(src_path)
tsc = pcbnew.LoadBoard(tsc_path)
netmap = json.load(open(netmap_path))["netMap"]  # sanitized -> original
nm = lambda n: netmap.get(n, n)
nets = {n.GetNetname(): n for n in board.GetNetsByNetcode().values()}
layer_of = {tsc.GetLayerName(l): l for l in range(pcbnew.PCB_LAYER_ID_COUNT)}


def L(name):
    return board.GetLayerID(name)


# --- footprints: same position + orientation as tscircuit placed them ---
tfp = {f.GetReference(): f for f in tsc.GetFootprints()}
worst = 0.0
for fp in board.GetFootprints():
    t = tfp[fp.GetReference()]
    fp.SetPosition(t.GetPosition())
    fp.SetOrientationDegrees(t.GetOrientationDegrees())
    # verify every copper pad of the real footprint coincides with a tscircuit pad
    # compare copper bounding-box centres (anchor-independent, works for custom polygon pads)
    tpads = [p.GetBoundingBox().GetCenter() for p in t.Pads()]
    for p in fp.Pads():
        if not p.IsOnCopperLayer():
            continue
        pos = p.GetBoundingBox().GetCenter()
        d = min(((pos.x - q.x) ** 2 + (pos.y - q.y) ** 2) ** 0.5 for q in tpads)
        worst = max(worst, pcbnew.ToMM(d))
print("max pad mismatch mm:", round(worst, 6))
assert worst < 1e-3, "pad geometry/placement mismatch"

# --- tracks and vias ---
n_seg = n_via = 0
for t in tsc.GetTracks():
    net = nets.get(nm(t.GetNetname()))
    if net is None:
        raise SystemExit(f"unknown net {t.GetNetname()}")
    if t.GetClass() == "PCB_VIA":
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(t.GetPosition())
        v.SetDrill(t.GetDrillValue())
        v.SetWidth(t.GetWidth(pcbnew.F_Cu))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(net)
        board.Add(v)
        n_via += 1
    else:
        s = pcbnew.PCB_TRACK(board)
        s.SetStart(t.GetStart())
        s.SetEnd(t.GetEnd())
        s.SetWidth(t.GetWidth())
        s.SetLayer(L(tsc.GetLayerName(t.GetLayer())))
        s.SetNet(net)
        board.Add(s)
        n_seg += 1

# --- zones (tscircuit copper pours) ---
n_zone = 0
for z in tsc.Zones():
    if z.GetIsRuleArea():  # tscircuit keepouts mirror the footprints' own rule areas
        continue
    nz = pcbnew.ZONE(board)
    nz.SetLayer(L(tsc.GetLayerName(z.GetLayer())))
    nz.SetNet(nets[nm(z.GetNetname())])
    nz.SetOutline(z.Outline())
    lid = nz.GetLayer()
    # keep tscircuit's own pour geometry as the fill (no KiCad refill)
    # circuit-json-to-kicad emits the pour fill as thousands of triangles; union them back
    # into the same geometry (area unchanged) so KiCad sees one copper region, not islands
    fill = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetLayer()))
    fill.Simplify()
    fill.Fracture()
    nz.SetFilledPolysList(lid, fill)
    nz.SetIsFilled(True)
    nz.SetLocalClearance(z.GetLocalClearance() if z.GetLocalClearance() is not None else 0.0)
    nz.SetMinThickness(z.GetMinThickness())
    nz.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    board.Add(nz)
    n_zone += 1

# --- board outline ---
n_edge = 0
for d in tsc.GetDrawings():
    if d.GetLayer() == tsc.GetLayerID("Edge.Cuts"):
        nd = d.Duplicate()
        nd.SetLayer(pcbnew.Edge_Cuts)
        board.Add(nd)
        n_edge += 1

print(f"segments {n_seg} vias {n_via} zones {n_zone} edge items {n_edge}")
pcbnew.SaveBoard(out_path, board)
