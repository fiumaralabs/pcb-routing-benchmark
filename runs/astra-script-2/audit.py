from layout import *
from math import hypot
import sys
def spacing(x,y,px,py,w,h,shape):
    r=min(w,h)*{0:0.5,2:0.5,4:.20}.get(shape,0)
    return hypot(max(abs(px-x)-w/2+r,0),max(abs(py-y)-h/2+r,0))-r
def measure(rt):
    vias=[]
    length=collections.defaultdict(float)
    violations=[]
    for group in rt:
        for n,z,d,points in group['items']:
            if z>=0:
                length[n]+=sum(math.dist(a,b) for a,b in zip(points,points[1:]))
                continue
            x,y=points[0]
            m,key=min((spacing(x,y,a,b,w,h,s),key) for key,(a,b,net,w,h,lay,s) in pads.items())
            vias.append([n,z,x,y,d,m,key])
            if m<d/2+.028 and (z!=-2 or key!='U5.49'):violations.append((n,x,y,round(m,4),key))
    return length,vias,violations
if __name__=='__main__':
    rt=json.load(open('work/fixed.json'))
    for f in sys.argv[1:]:rt+=json.load(open(f))
    length,vias,bad=measure(rt)
    print('length',round(sum(length.values()),2),'via count',len(vias),'GND',sum(n=='GND' for n,*_ in vias))
    for violation in bad:print(*violation)
    print('RF, USB',[(n,round(length[n],4)) for n in ('LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH1','RF_MATCH2','BLE_UFL','MODEM_USB_DP','MODEM_USB_DN')])
