"""usage: ctx.py <file> <regex> [before] [after] [max]  -> unique contexts around regex matches in a minified bundle"""
import re, sys
s = open(sys.argv[1]).read()
b, a, mx = (int(x) for x in (sys.argv[3:6] + ["80", "160", "20"][len(sys.argv) - 3:]))
seen = set()
for m in re.finditer(sys.argv[2], s):
    c = s[max(0, m.start() - b):m.end() + a].replace("\n", " ")
    if c not in seen:
        seen.add(c)
        print(m.start(), "|", c)
        if len(seen) >= mx:
            break
