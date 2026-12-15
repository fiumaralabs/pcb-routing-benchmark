from layout import *
import sys
if __name__=="__main__":sys.modules["wiring"]=sys.modules[__name__]
from math import hypot
route=[]
def step(name):
    route.append(dict(name=name,items=[]))
def pt(p):
    if type(p)==str:return pads[p][:2]
    return (round(p[0],6),round(p[1],6))
def trace(n,z,w,*points):
    assert n in netnames,n
    for p in points:
        if isinstance(p,str):assert pads[p][2]==n,(p,n)
    ps=[]
    for p in points:
        if ps and pt(p)==ps[-1]:continue
        ps.append(pt(p))
    for (x,y),(a,b) in zip(ps,ps[1:]):
        if min(abs(a-x),abs(b-y),abs(abs(a-x)-abs(b-y)))>0.00001: raise ValueError(f"{n} angle {(x,y),(a,b)}")
    if len(ps)>1:route[-1]['items'].append((n,z,w,ps))
def top(*ps,w=.127,n=None,z=0):
    if n==None:n=next(pads[p][2] for p in ps if type(p)==str)
    trace(n,z,w,*ps)
def via(n,x,y,d=.3,capped=False):
    route[-1]['items'].append((n,-2 if capped else -1,d,[pt((x,y))]))
    return pt((x,y))
def gnd(*coords):
    for x,y in coords:via('GND',x,y)
def elbow(a,b,first=False):
    x,y=pt(a);u,v=pt(b)
    r=min(abs(x-u),abs(y-v))
    dx=math.copysign(r,u-x);dy=math.copysign(r,v-y)
    return pt((x+dx,y+dy) if first else (u-dx,v-dy))
def link(a,b,w=.127,first=False,**params):
    top(a,elbow(a,b,first),b,w=w,**params)
def rf():
    step('LTE / direct top launch')
    top('U3.35','J1.1',w=.199)
    step('LTE / coax grounds')
    gnd((5.55,5.84),(7.20,5.84),(5.55,6.74),(7.20,6.57),(4.9,1.96),(7.85,1.96))
    step('GNSS / direct top launch')
    top('U10.B9','J10.1',w=.199)
    step('GNSS / paired ground vias')
    gnd((19.44,24.94),(19.44,25.96),(19.44,23.98),(19.44,26.93),(23.385,24.35),(23.32,26.93))
    step('2.4 GHz / QFN breakout')
    top('U5.31','L4.1',w=.199)
    step('2.4 GHz / first shunt')
    top('L4.2',(rx,9.59),'L5.1',w=.199)
    top((rx,9.59),'C40.1',w=.199)
    step('2.4 GHz / second shunt')
    top('L5.2',(rx,8.05),'L6.1',w=.199)
    top((rx,8.05),'C41.1',w=.199)
    step('2.4 GHz / connector and final shunt')
    top('L6.2',(rx,6.65),'J2.1',w=.199)
    top((rx,6.65),'C42.1',w=.199)
    step('2.4 GHz / matching returns')
    gnd((28.92,9.59),(28.92,8.05),(28.92,6.65),(26.42,9.45),(26.407,6.99),(26.33,6.47))
    step('2.4 GHz / shell and line reference')
    gnd((25.46,2.4),(28.41,2.4),(24.55,4.62),(29.32,4.62))
def localnets():
    step('High frequency crystal / XC1')
    top('U5.34',(25.735,9.97),(25.05,9.285),(25.05,8.33),'Y1.1',w=.135)
    step('High frequency crystal / XC2')
    top('U5.35',(25.335,10.42),(24.83,9.915),(24.83,9.56),(24.35,9.08),'Y1.3',w=.135)
    step('Crystal case bonds')
    gnd((24.35,6.91),(25.72,9.43))
    step('Low frequency crystal / XL1')
    top('U5.1',(24.935,18.33),(24.42,18.845),'Y2.1',w=.135)
    step('Low frequency crystal / XL2')
    top('U5.2',(25.335,18.83),(26.305,19.8),'Y2.2',w=.135)
    step('USB / D+ outer-row escape and launch')
    top('U3.59',(17.775,8.60),(17.925,8.45),(17.925,3.50),(20.945,.48),'J20.46',w=.158)
    step('USB / D- outer-row escape and launch')
    top('U3.60',(16.575,8.60),(16.825,8.35),(16.825,4.175736),(19.675,1.325736),'J20.47',w=.158)
    step('Modem status / series element')
    top('U3.25','R72.2')
    step('Modem I/O / bypass')
    top('U3.24',(18.475,6.32),(19.175,5.62),'C22.1',w=.36)
    gnd((20.13,4.41))
    step('Modem CTS / series element')
    top('U3.23',(19.575,6.42),(20.3,5.695),(21.005,5.695),(21.38,5.32),'R70.2')
    step('Modem RTS / series element')
    link('U3.22','R71.2',first=False)
    step('Modem debug / receive')
    link('R74.2','U3.38',first=True)
    step('Modem debug / transmit')
    link('R75.2','U3.39',first=True)
    step('GNSS / reserved link')
    top('U10.D2','U10.E2')
    step('GNSS / configuration F9')
    top('U10.F9',(19.36,27.45),(19.77,27.86),(21.64,27.86),(22.04,28.26),'R81.1')
    step('Clock and data pull-ups')
    top('R90.2',(31.55,19.78),(31.55,20.61),(32.155,21.215),'J20.31')
    top('R91.2',(30.95,21.28),(32.155,22.485),'J20.30')
def fixed():
    rf()
    localnets()
    from power import supply
    supply()
    import local
    local.sim()
    local.host()
    import bank
    bank.breakout()
    bank.serial()
    import escape
    escape.hostpins()
    import fanout
    fanout.fanout()
    return route
if __name__=="__main__":
    fixed()
    json.dump(route,open("work/fixed.json","w"))
