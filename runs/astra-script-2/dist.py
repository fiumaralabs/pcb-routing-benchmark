from audit import *
r=json.load(open('work/fixed.json'))+json.load(open('work/more.json'))
if len(sys.argv)>1:r+=json.load(open(sys.argv[1]))
L,vs,bad=measure(r)
def near(r):
    ret=[]
    for p,(x,y,n,w,h,z,s) in pads.items():
        if n!='GND' or z==-1 or not p.startswith(r+'.'):continue
        dr,pt=min((math.dist((x,y),(u,v)),(u,v)) for net,_,u,v,*_ in vs if net=='GND')
        ret.append((p.split('.')[1],x,y,round(dr,2),pt))
    return ret
for r in ['J20','U10','U8','Q1','U5','J1','J2','J10']:
 print(r,' '.join(f'{p} {x},{y} ({d})' for p,x,y,d,_ in near(r) if d>.9))
print('Decoupling / GND path >1mm')
for r in place:
 if r[0]=='C':
    for p,x,y,d,a in near(r):
        if d>1:print(r,x,y,d,a)
print('farthest ground via distances',sorted(near('U3'),key=lambda a:-a[3])[:8])
