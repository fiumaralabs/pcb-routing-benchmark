from audit import *
r=json.load(open("work/fixed.json"))+json.load(open("work/more.json"))
def obstacles(r):
    boxes=[]
    spans=[]
    for p,(x,y,n,w,h,z,sh) in pads.items():
        if p.startswith('L1.'):w,h=1.5,3.8
        boxes.append((x,y,w,h,sh,.22 if n=='GND' else .34 if n in ('LTE_ANT','BLE_UFL','HOST_RF','RF_MATCH1','RF_MATCH2','GNSS_ANT') else .31,p))
    boxes.extend([(6.375,3.915,4,3.15,1,.21,'J1'),(26.935,4.435,4,3.15,1,.21,'J2'),(21.365,25.45,3.15,4,1,.21,'J10')])
    for step in r:
        for n,z,d,ps in step['items']:
            if z<0:
                x,y=ps[0];boxes.append((x,y,0,0,0,max(.44,.15+d/2+.155),n))
            elif n!='GND':
                for (a,b),(c,e) in zip(ps,ps[1:]):
                    span2=(c-a)**2+(e-b)**2
                    if span2>0:spans.append((a,b,c-a,e-b,span2,.31+d/2,n))
    return boxes,spans
boxes,spans=obstacles(r)
def ok(x,y):
    lo=10
    key=''
    for u,v,w,h,s,r,p in boxes:
        if abs(x-u)>w/2+r+.06 or abs(y-v)>h/2+r+.06:continue
        d=spacing(x,y,u,v,w,h,s)-r
        if d<lo:lo,key=d,p
    for a,b,du,dv,ll,r,n in spans:
        if x<min(a,a+du)-r-.07 or x>max(a,a+du)+r+.07 or y<min(b,b+dv)-r-.07 or y>max(b,b+dv)+r+.07:continue
        t=max(0,min(1,((x-a)*du+(y-b)*dv)/ll))
        d=hypot(x-a-du*t,y-b-dv*t)-r
        if d<lo:lo,key=d,n
    return lo,key
def nearest(x,y,r=1.0):
    rs=math.ceil(r/.05)
    for d,i,j in sorted((i*i+j*j,i,j) for i in range(-rs,rs+1) for j in range(-rs,rs+1) if i*i+j*j<=rs*rs):
        p=(round(x+.05*i,4),round(y+.05*j,4))
        dist,block=ok(*p)
        if dist>-.00001:return p
    return None
def group(name,*requests):
    items=[]
    for xy in requests:
        best=nearest(*xy)
        if best!=xy:
            print(name,xy,ok(*xy)[1],'=>',best)
        if best:
            items.append(('GND',-1,.30,[best]))
            boxes.append((*best,0,0,0,1.01,'other'))
    if items:st.append({'name':name,'items':items})
st=[]
group('Thermal escape / center row',(12.075,14.475),(13.875,14.475),(10.075,14.475),(15.875,14.475))
group('Thermal escape / top lands',(12.075,12.475),(14.775,12.475),(17.65,13.50),(19.45,13.50),(20.5,14.6))
group('Thermal escape / bottom lands',(12.075,16.475),(13.875,16.475),(16.5,18.55),(19.375,17.50))
group('Modem / reference at west ground ring',(6.0,9.85),(6.0,13.70),(6.0,16.18),(6.0,19.65))
group('Modem / perimeter returns',(9.5,8.35),(8.2,12.3),(9.05,16.77),(8.025,20.53),(11.25,20.5),(15.3,20.5),(18.175,15.2))
group('Modem / edge guard returns',(15.19,8.14),(16.375,8.22),(11.875,8.15))
group('Serial and USB / return paths',(9.65,10.48),(15.95,10.50),(18.4,8.44),(18.48,2.4))
group('GNSS / digital ground',(15.9,25.60),(15.5,27.45))
group('Flash / VSS and exposed pad',(30.01,27.66),(29.98,23.54),(26.42,23.54),(25.7,26.8))
group('Return near regulator capacitors',(23.63,20.62),(31.45,11.86))
json.dump(st,open('work/stitch.json','w'),indent=1)
print('ground stitches',sum(len(g['items']) for g in st))
