# keepin.py board.kicad_pcb — courtyard overhang beyond the castellation keep-in (x ±15, y ±14 around J20), check only
import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
c0 = b.FindFootprintByReference("J20").GetPosition(); out = {}
for f in b.GetFootprints():
    if f.GetReference() == "J20": continue
    cy = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    o = max(-15 - mm(cy.GetLeft() - c0.x), mm(cy.GetRight() - c0.x) - 15, -14 - mm(cy.GetTop() - c0.y), mm(cy.GetBottom() - c0.y) - 14)
    if o > 1e-4: out[f.GetReference()] = round(o, 3)
print(sys.argv[1].split("/")[-2], json.dumps(out))
