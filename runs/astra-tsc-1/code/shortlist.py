import json,random
r=random.Random(584)
a=json.load(open('cache/macro.json'))
vs=[]
for x in a:
    o=x['o']
    if x['q']['score']-x['q']['imp']>414 or not o['gnss'].endswith('J10'):continue
    score=x['q']['score']-x['q']['imp']+r.random()*17
    if len(o['power'].split())==2:score+=4
    if o['g0']<3:score+=4
    if o['extra5']<.1:score+=1.5
    vs.append((score,o))
opts=[o for score,o in sorted(vs)[:90]]
print(len(opts))
json.dump(opts,open('cache/fine.json','w'))
