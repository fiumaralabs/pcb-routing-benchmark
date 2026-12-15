import os,subprocess,sys,json,concurrent.futures,collections,time
mode,n=sys.argv[1:3]
n=int(n)
name=sys.argv[3] if len(sys.argv)>3 else mode
threads=int(sys.argv[4]) if len(sys.argv)>4 else 9
def run(i):
    path=f'logs/{name}-{i}'
    with open(path+'.jsonl','w') as f,open(path+'.log','w') as err:
        subprocess.run(['bun','code/search.ts',mode,str(i),str(n),str(threads)],stdout=f,stderr=err,check=True)
    return [json.loads(row) for row in open(path+'.jsonl')]
start=time.monotonic()
with concurrent.futures.ThreadPoolExecutor(threads) as ex: items=sum(ex.map(run,range(threads)),[])
print(f"{time.monotonic()-start:.1f}s",len(items),collections.Counter(x.get('failed','success') for x in items))
good=sorted([x for x in items if not x.get('failed')],key=lambda x:x['q']['score'])
json.dump(good,open(f'cache/{name}.json','w'))
for x in good[:5]:print(x['i'],x['summary'],x['pos'])
