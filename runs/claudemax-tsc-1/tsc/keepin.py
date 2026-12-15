# Exact KiCad-courtyard check: footprint courtyard (board.json, KiCad Y-down) placed at
# tscircuit footprint_origin with ccw rotation, in tscircuit (Y-up) coordinates.
import json, sys, math
cj=json.load(open(sys.argv[1]))
fps={f['ref']:f for f in json.load(open('/benchmark/runs/claudemax-tsc-1/work/board.json'))}
src={e['source_component_id']:e['name'] for e in cj if e['type']=='source_component'}
boxes={}
for c in cj:
    if c['type']!='pcb_component': continue
    r=src[c['source_component_id']]
    if r=='J20': continue
    l,t,rr,b=fps[r]['courtyard']
    a=math.radians(c['rotation']); ca,sa=math.cos(a),math.sin(a)
    ox,oy=c['footprint_origin']['x'],c['footprint_origin']['y']
    pts=[]
    for x,y in ((l,t),(rr,t),(rr,b),(l,b)):
        X,Y=x,-y   # to Y-up
        pts.append((ox+X*ca-Y*sa, oy+X*sa+Y*ca))
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    boxes[r]=(min(xs),min(ys),max(xs),max(ys))
xs=[v for bx in boxes.values() for v in (bx[0],bx[2])]; ys=[v for bx in boxes.values() for v in (bx[1],bx[3])]
print('parts %d  cluster x[%.2f,%.2f] y[%.2f,%.2f]' % (len(boxes),min(xs),max(xs),min(ys),max(ys)))
bad=[(r,[round(v,2) for v in bx]) for r,bx in boxes.items() if bx[0]<-15.001 or bx[2]>15.001 or bx[1]<-14.001 or bx[3]>14.001]
print('outside keep-in rect:', len(bad), bad[:10])
ov=[]; ks=list(boxes)
for i in range(len(ks)):
    for j in range(i+1,len(ks)):
        a,c2=boxes[ks[i]],boxes[ks[j]]
        if a[0]<c2[2]-1e-6 and c2[0]<a[2]-1e-6 and a[1]<c2[3]-1e-6 and c2[1]<a[3]-1e-6:
            d=min(c2[2]-a[0], a[2]-c2[0], c2[3]-a[1], a[3]-c2[1]); ov.append((ks[i],ks[j],round(d,3)))
print('courtyard overlaps:', len(ov), sorted(ov,key=lambda o:-o[2])[:20])
