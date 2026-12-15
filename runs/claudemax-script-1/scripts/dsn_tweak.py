# Freerouting input tweaks: inner GND layers as power planes, 0.3 mm power width,
# 0.35/0.15 signal vias (0.1 annular so 0.1 mm copper clearance also meets 0.2 hole clearance).
import re, sys
s = open(sys.argv[1]).read()
for L in ("In1.Cu", "In4.Cu", "B.Cu"):   # B.Cu stays solid GND under the solder-down module
    s = s.replace("(layer %s\n      (type signal)" % L, "(layer %s\n      (type power)" % L)
s = re.sub(r'(\(class Power,Default[^\n]*\n(?:.*\n){0,6}?\s*\(width )500', r'\g<1>300', s)
i = s.index('(padstack "Via[0-5]_300:150_um"'); j = s.index("(attach off)", i)
s = s[:i] + s[i:j].replace("300)", "350)") + s[j:]
# a power layer needs a plane or Freerouting routes on it anyway: clone the In4 GND plane onto B.Cu
m = re.search(r'    \(plane GND \(polygon In4\.Cu[^)]*\)\)\n', s)
s = s[:m.end()] + m.group(0).replace("In4.Cu", "B.Cu") + s[m.end():]
open(sys.argv[2], "w").write(s)
