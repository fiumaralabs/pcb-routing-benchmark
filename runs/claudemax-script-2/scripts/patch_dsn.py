"""Router-side rule tweaks (KiCad project untouched): 0.13 mm clearance so via holes keep 0.2 mm,
0.3 mm power stubs, scripted RF wires protected, boundary pulled in 0.15 mm for the 0.25 mm edge rule."""
import re, sys
src, dst = sys.argv[1:3]
s = open(src).read()
import re as _re
RF = ('LTE_ANT', 'GNSS_ANT', 'HOST_RF', 'RF_MATCH1', 'RF_MATCH2', 'BLE_UFL')
s = _re.sub(r'(\(wire \(path [^\n]*?\(net "?([^")]*)"?\)\(type )route\)',
            lambda m: m.group(1) + ('protect' if any(k in m.group(2) for k in RF) else 'route') + ')', s)
s = s.replace('(clearance 100)', '(clearance 130)')
i = s.index('(class Power,Default'); j = s.index('(width 500)', i)
s = s[:j] + '(width 300)' + s[j + 11:]
m = re.search(r'\(boundary\s*\(path pcb 0\s+([\d\s.\-]+)\)', s)
nums = [float(v) for v in m.group(1).split()]
xs, ys = nums[0::2], nums[1::2]
x0, x1, y0, y1 = min(xs) + 150, max(xs) - 150, min(ys) + 150, max(ys) - 150
new = f'(boundary\n      (path pcb 0  {x1:g} {y0:g}  {x0:g} {y0:g}  {x0:g} {y1:g}  {x1:g} {y1:g}  {x1:g} {y0:g})'
s = s[:m.start()] + new + s[m.end():]
open(dst, 'w').write(s)
