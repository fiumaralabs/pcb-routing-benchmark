# Render helper (read-only on the board): takes the all-layer kicad-cli SVG and makes the plane/pour
# layers translucent on a dark background so every layer stays visible in combined.png.
# usage: combined.py in.svg out.svg
import re, sys
OP = {"7FC87F": 0.30, "4FCBCB": 0.30, "4D7FC4": 0.40,   # In1 GND plane, In3 power planes, B.Cu pour
      "DB628B": 1.0, "CE7D2C": 1.0, "C83434": 0.55}      # In4, In2 signals, F.Cu (tracks + GND pour)
s = open(sys.argv[1]).read()
s = re.sub(r"(fill|stroke):#([0-9A-F]{6}); (fill|stroke)-opacity:1\.0000",
           lambda m: f"{m[1]}:#{m[2]}; {m[3]}-opacity:{OP.get(m[2], 1.0):.2f}", s)
s = re.sub(r'width="[\d.]+mm" height="[\d.]+mm" viewBox="[^"]+">',
           'width="1000px" height="1000px" viewBox="-1.2 -2.2 35.4 35.4">\n<rect x="-5" y="-5" width="50" height="50" fill="#10141c"/>', s, count=1)
open(sys.argv[2], "w").write(s)
