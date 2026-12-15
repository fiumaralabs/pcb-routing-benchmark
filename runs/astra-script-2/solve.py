import os,subprocess,sys,math,json,collections
from layout import *
from wiring import fixed
steps=fixed()
fixed_count=len(steps)
if os.path.exists("work/override.json"):
    steps+=json.load(open("work/override.json"))
def generate(program):
    obs=[]
    terminals=collections.defaultdict(list)
    for k,(x,y,n,w,h,z,s) in pads.items():
        if z==0:continue
        obs.append((n or 'NC',z,x-w/2,y-h/2,x+w/2,y+h/2,.100,1))
        if z<0:
            terminals[n].append((min(32.45,max(.55,x)),min(30.45,max(.55,y))))
    for step in steps:
        for n,z,d,points in step['items']:
            if z<0:
                x,y=points[0]
                r=max(d/2+.1,d/4+.2)
                obs.append((n,-1,x,y,x,y,r,0))
                terminals[n].append((x,y))
            elif z in (5,3):
                for a,b in zip(points,points[1:]):obs.append((n,z,*a,*b,.1+d/2,0))
    data=[str(len(obs))]+[' '.join(map(str,x)) for x in obs]
    for row in program.splitlines():
        if not row.strip() or row.strip()[0]=='#':continue
        n,opt,*rev=row.split()
        ends=terminals[n]
        if n=='SIM1_DET_N':ends=ends[1:]
        assert len(ends)==2,(n,ends)
        if rev:ends=ends[::-1]
        data.append(' '.join(map(str,[n,*ends[0],*ends[1],opt])))
    return '\n'.join(data)+'\n'
def run(program):
    data=generate(program)
    Path=None
    open('work/request.txt','w').write(data)
    paths=subprocess.check_output(['./maze'],input=data,text=True,timeout=140).splitlines()
    extra=steps[fixed_count:]
    for row in paths:
        n,l,*nums=row.split()
        if int(l)==0:
            print('FAILED',n);continue
        ps=list(zip(map(float,nums[::2]),map(float,nums[1::2])))
        print(n,l,*ps)
        extra.append({'name':n+' / '+('bottom' if int(l)==5 else 'inner layer'),'items':[[n,int(l),.127,ps]]})
    json.dump(extra,open('work/more.json','w'),indent=1)
if __name__=='__main__':run(open("order").read())
