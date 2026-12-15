"""board SVGs tiled into one square PNG (nested SVGs, rendered by qlmanage, which only makes square thumbnails).
usage: mosaic.py out.png a.svg [b.svg ...]"""
import math, re, subprocess, sys, os

out, svgs = sys.argv[1], sys.argv[2:]
cols = math.ceil(math.sqrt(len(svgs)))
S = 3200 // cols


def panel(path, i):
    s = open(path).read()
    s = s[s.index('<svg'):]
    e = s.index('>')
    vb = re.search(r'viewBox="([^"]+)"', s[:e]).group(1)
    return f'<svg x="{i % cols * S + 20}" y="{i // cols * S + 20}" width="{S - 40}" height="{S - 40}" viewBox="{vb}">' + s[e + 1:]


w = S * cols
tmp = out[:-4] + '.mosaic.svg'              # never the same file as an input
open(tmp, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{w}" '
                     f'viewBox="0 0 {w} {w}"><rect width="{w}" height="{w}" fill="white"/>' + ''.join(panel(p, i) for i, p in enumerate(svgs)) + '</svg>')
subprocess.run(['qlmanage', '-t', '-s', str(w), '-o', os.path.dirname(os.path.abspath(out)), tmp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.replace(tmp + '.png', out)
os.remove(tmp)
