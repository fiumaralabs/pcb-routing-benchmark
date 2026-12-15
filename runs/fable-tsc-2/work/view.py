"""Quick look at a tscircuit circuit.json: view.py circuit.json out.png [layers]  (debug aid only)."""
import json, sys
from PIL import Image, ImageDraw
cj = json.load(open(sys.argv[1])); S = 34; W, H = 36, 34
only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
im = Image.new("RGB", (W * S, H * S), "black"); d = ImageDraw.Draw(im, "RGBA")
X = lambda x: (x + W / 2) * S; Y = lambda y: (H / 2 - y) * S
box = lambda cx, cy, w, h: [X(cx - w / 2), Y(cy + h / 2), X(cx + w / 2), Y(cy - h / 2)]
names = {c["source_component_id"]: c["name"] for c in cj if c["type"] == "source_component"}
comp = {c["pcb_component_id"]: c for c in cj if c["type"] == "pcb_component"}
d.rectangle(box(0, 0, 33, 31), outline="yellow"); d.rectangle(box(0, 0, 30, 28), outline=(90, 90, 0))
COL = {"top": (255, 60, 60, 200), "inner1": (60, 200, 60, 200), "inner2": (255, 160, 0, 200), "inner3": (200, 60, 255, 200), "inner4": (0, 200, 255, 200), "bottom": (70, 110, 255, 200)}
for e in cj:
    t = e["type"]
    if t == "pcb_smtpad":
        if e["shape"] == "circle": r = e["radius"]; d.ellipse(box(e["x"], e["y"], 2 * r, 2 * r), fill=(150, 40, 40) if e["layer"] == "top" else (40, 60, 150))
        elif "width" in e:
            rot = e.get("ccw_rotation", 0); w, h = (e["height"], e["width"]) if round(rot / 90) % 2 else (e["width"], e["height"])
            d.rectangle(box(e["x"], e["y"], w, h), fill=(150, 40, 40) if e["layer"] == "top" else (40, 60, 150))
    elif t == "pcb_plated_hole":
        rot = e.get("ccw_rotation", 0); w, h = e.get("outer_width", 1), e.get("outer_height", 1)
        if round(rot / 90) % 2: w, h = h, w
        d.rectangle(box(e["x"], e["y"], w, h), fill=(150, 130, 30))
for e in cj:
    if e["type"] == "pcb_courtyard_rect":
        q = round(e.get("ccw_rotation", 0) / 90) % 2; w, h = (e["height"], e["width"]) if q else (e["width"], e["height"])
        d.rectangle(box(e["center"]["x"], e["center"]["y"], w, h), outline=(200, 200, 200))
        c = comp[e["pcb_component_id"]]; d.text((X(e["center"]["x"]) - 8, Y(e["center"]["y"]) - 5), names.get(c["source_component_id"], "?"), fill="white")
nv = 0
for e in cj:
    if e["type"] == "pcb_trace":
        pts = e["route"]
        for a, b in zip(pts, pts[1:]):
            if a.get("route_type") == "wire" and b.get("route_type") == "wire" and a["layer"] == b["layer"] and (not only or a["layer"] in only):
                d.line([X(a["x"]), Y(a["y"]), X(b["x"]), Y(b["y"])], fill=COL.get(a["layer"], (255, 255, 255, 200)), width=max(1, round(a.get("width", 0.15) * S)))
    elif e["type"] == "pcb_via":
        nv += 1; r = e.get("outer_diameter", 0.3) / 2; d.ellipse(box(e["x"], e["y"], 2 * r, 2 * r), outline="white", fill=(120, 120, 120))
im.save(sys.argv[2]); print("saved", sys.argv[2], "vias", nv)
