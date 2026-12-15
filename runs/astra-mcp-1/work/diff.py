import json,re,sys,collections
def rt(e):
 n,l,x,y,X,Y,w,d=e
 a,b=sorted([(round(x,4),round(y,4)),(round(X,4),round(Y,4))])
 return (n,l,*a,*b,round(w,5),d)
actual=json.load(open("work/measured.json"))[1]
plan=json.load(open("work/tmp/actions.json"))
if len(sys.argv)>1:plan=dict(list(plan.items())[:int(sys.argv[1])])
expect=[t for a in plan.values() for t in a]
a=collections.Counter(map(rt,actual))
p=collections.Counter(map(rt,expect))
print('board',len(actual),'plan',len(expect),'extra',sum((a-p).values()),'missing',sum((p-a).values()))
if a!=p:
 print('extras',list(a-p)[:8]);print('missing',list(p-a)[:8])
out=[]
for k,v in (p-a).items():out.extend([list(k)]*v)
json.dump({'Adjustment':out},open('work/tmp/changes.json','w'))
ids=json.load(open("work/tmp/ids.json"))
to_remove=[]
extra=a-p
for t,id in zip(actual,ids):
 if extra[rt(t)]>0:to_remove.append(id);extra[rt(t)]-=1
json.dump(to_remove,open("work/tmp/remove.json","w"))
