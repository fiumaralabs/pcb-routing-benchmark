# Reconstruct an intermediate placement board for a frame (temp copy only; deliverable untouched).
import sys, json, pcbnew
final, parked, out = sys.argv[1], sys.argv[2], sys.argv[3]
placed = set(json.loads(sys.argv[4])); outline = sys.argv[5] == '1'
b = pcbnew.LoadBoard(final); p = pcbnew.LoadBoard(parked)
for fp in b.GetFootprints():
    r = fp.GetReference()
    if r not in placed:
        q = p.FindFootprintByReference(r)
        fp.SetOrientationDegrees(q.GetOrientationDegrees()); fp.SetPosition(q.GetPosition())
if not outline:
    for d in list(b.GetDrawings()):
        if d.GetLayer() == pcbnew.Edge_Cuts: b.Remove(d)
for t in list(b.GetTracks()): b.Remove(t)
pcbnew.SaveBoard(out, b)
