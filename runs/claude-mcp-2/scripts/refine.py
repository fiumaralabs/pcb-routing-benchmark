import sys
pts=[tuple(map(float,a.split(','))) for a in sys.argv[2:]]
sys.argv=sys.argv[:2]
exec(open('scripts/viaspots.py').read().split("for z in b.Zones():")[0])
for cx,cy in pts:
    best=max((margin(cx+i*0.005,cy+j*0.005),round(cx+i*0.005,3),round(cy+j*0.005,3)) for i in range(-16,17) for j in range(-16,17))
    print((cx,cy),'->',best, 'check', round(margin(cx,cy),4))
