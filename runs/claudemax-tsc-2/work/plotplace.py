"""Labeled placement plot (courtyard boxes + refs + pads) -> SVG. read-only."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
S = 30  # px per mm
ox, oy = 100 - 17, 100 - 16
col = {"U3": "#c33", "U5": "#36c", "U8": "#3a3", "U10": "#a3a", "U1": "#c80", "J": "#088"}
el = []
def X(x): return (mm(x) - ox) * S
def Y(y): return (mm(y) - oy) * S
for fp in b.GetFootprints():
    ref = fp.GetReference()
    for p in fp.Pads():
        if not len(p.GetLayerSet().CuStack()): continue
        bb = p.GetBoundingBox()
        c = "#bbb" if p.GetNetname() == "GND" else ("#f99" if p.GetNetname() in ("VIN", "VDD_HOST_1V8") else "#999")
        if p.IsOnLayer(pcbnew.B_Cu) and not p.IsOnLayer(pcbnew.F_Cu): c = "#9cf"
        el.append(f'<rect x="{X(bb.GetLeft()):.1f}" y="{Y(bb.GetTop()):.1f}" width="{mm(bb.GetWidth())*S:.1f}" height="{mm(bb.GetHeight())*S:.1f}" fill="{c}"/>')
    if ref == "J20": continue
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        bb = cy.BBox()
        k = ref if ref in col else ("J" if ref.startswith("J") else None)
        stroke = col.get(k, "#555")
        el.append(f'<rect x="{X(bb.GetLeft()):.1f}" y="{Y(bb.GetTop()):.1f}" width="{mm(bb.GetWidth())*S:.1f}" height="{mm(bb.GetHeight())*S:.1f}" fill="none" stroke="{stroke}" stroke-width="2"/>')
        fs = 26 if ref[0] in "UJ" else 13
        el.append(f'<text x="{X(bb.GetCenter().x):.1f}" y="{Y(bb.GetCenter().y)+fs/3:.1f}" font-size="{fs}" text-anchor="middle" font-family="Helvetica" fill="#000">{ref}</text>')
for ref, num in (("U3", "35"), ("U3", "42"), ("U3", "43"), ("U5", "31"), ("U10", "B9"), ("U3", "1"), ("U5", "21"), ("U8", "1")):
    fp = b.FindFootprintByReference(ref)
    for p in fp.Pads():
        if p.GetNumber() == num:
            el.append(f'<circle cx="{X(p.GetPosition().x):.1f}" cy="{Y(p.GetPosition().y):.1f}" r="7" fill="none" stroke="#f0f" stroke-width="3"/><text x="{X(p.GetPosition().x)+8:.1f}" y="{Y(p.GetPosition().y)-8:.1f}" font-size="14" fill="#f0f">{ref}.{num}</text>')
W, H = 34 * S, 32 * S
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#fff"/><rect x="{0.5*S}" y="{0.5*S}" width="{33*S}" height="{31*S}" fill="none" stroke="#000"/>{"".join(el)}</svg>'
open(sys.argv[2], "w").write(svg)
