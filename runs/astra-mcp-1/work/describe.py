import json,re,sys
D=json.load(open('work/parked.json'))[0]
def short(n):return 'NC' if n.startswith('unconnected') else n.split('/')[-1]
def bbox(ct):return [fn(t[i] for t in ct) for i,fn in enumerate([min,min,max,max])]
def desc(r):
 d=D[r];x,y=d['p']; rel=lambda b:tuple(round(q-[x,y][i%2],4) for i,q in enumerate(b))
 print(r,d['v'],rel(d['bb']),rel(bbox(d['ct'])) if d['ct'] else '-', 'REF' if d['ref'] else '',end=': ')
 if len(d['pads'])>2:print()
 for a in d['pads']:
  n,net,px,py,l,t,rr,bb,sh,fr,ba,h,rd=a
  print(f"{n} {short(net)} {round(px-x,5):g},{round(py-y,5):g} {rr-l:g}x{bb-t:g} {sh}"+("B" if not fr else "")+("+" if h else ""),end='\n' if len(d['pads'])>2 else ' | ')
 print()
if __name__=='__main__':
 for r in sorted(D,key=lambda r:(len(D[r]['pads']),r)):
  if len(sys.argv)>1 and r not in sys.argv:continue
  desc(r)
