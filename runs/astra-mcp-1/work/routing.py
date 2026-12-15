"""Plan discrete MCP trace and via calls. Geometry calculations only."""
import sys,json,math,collections
sys.path.insert(0,'work/tmp/deps')
from shapely.geometry import Point,box,LineString
from shapely import STRtree
from describe import short
I,groups,P=json.load(open('work/plan.json'))
N={short(e[0]):e[0] for e in P.values()}
RF={'HOST_RF','RF_MATCH1','RF_MATCH2','BLE_UFL','LTE_ANT','GNSS_ANT'}
layers=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
actions={}
def xy(p):return tuple(P[p][1:3]) if isinstance(p,str) else tuple(round(c,6) for c in p)
def step(s):global name;name=s;actions[s]=[]
def w(net,width,*ps,l=0):
 n=N.get(net,net)
 for p in ps:
  if isinstance(p,str):assert P[p][0]==n,(p,n,P[p])
 for a,b in zip(ps,ps[1:]):
  x,y=xy(a);X,Y=xy(b)
  if (x,y)==(X,Y):continue
  if min(abs(X-x),abs(Y-y),abs(abs(X-x)-abs(Y-y)))>0.000002: print('Angle',net,a,b,x,y,X,Y)
  actions[name].append([n,layers[l],x,y,X,Y,width,0])
def v(net,*ps):
 for p in ps:
  a,b=xy(p);actions[name].append([N.get(net,net),'F.Cu',a,b,a,b,.30,.15])
def g(*ps):v('GND',*ps)
def rec(l,t,h,b,rad):
 if rad<.0001:return box(l,t,h,b)
 rad=min(rad,(h-l)/2-1e-8,(b-t)/2-1e-8)
 return box(l+rad,t+rad,h-rad,b-rad).buffer(rad,quad_segs=20)
def db(entries,verbose=True):
 keys=[]; shapes=[]; meta=[]
 def put(s,id,n,L,drill,pad):
  keys.append(id);shapes.append(s);meta.append((n,L,drill,pad))
 for k,(n,x,y,l,t,h,b,sh,fr,ba,dr,rd) in P.items():
  s=rec(l,t,h,b,(min(h-l,b-t)/2 if sh in [0,2] else rd if sh==4 else 0))
  put(s,k,n,63 if dr else 1 if fr else 32,dr,True)
 for group,a in entries.items():
  for j,(n,L,x,y,X,Y,d,dr) in enumerate(a):
   shape=Point(x,y).buffer(d/2,quad_segs=20) if dr else LineString([(x,y),(X,Y)]).buffer(d/2,quad_segs=20)
   put(shape,f'{group}[{j}] {short(n)} {(x,y)}-{(X,Y)}',n,63 if dr else 1<<layers.index(L),dr,False)
 tr=STRtree(shapes);errors=[]
 for i,s in enumerate(shapes):
  n,L,dr,pad=meta[i]
  if pad:continue
  l,t,r,b=s.bounds
  for h in tr.query(box(l-.4,t-.4,r+.4,b+.4)):
   if h>=i:continue
   nn,LL,dd,pp=meta[h]
   if not L&LL:continue
   dist=s.distance(shapes[h])
   clearance=max(.15 if short(n) in RF or short(nn) in RF else .10,.125 if dr or (dd and not pp) else 0) if n!=nn else 0
   if pp and dr and not dd:clearance=max(.025,clearance)
   if dr and dd:clearance=max(.075,clearance)
   if dist<clearance-2e-6 or (dr and pp and s.intersects(shapes[h])):
    errors.append((round(dist,5),clearance,keys[i],keys[h]))
    if verbose: print('space',*errors[-1])
 return errors
def done():
 total=sum(map(len,actions.values()))
 print(len(actions),'steps',total,'actions',sum(bool(e[-1]) for a in actions.values() for e in a),'vias')
 print(len(db(actions)),'proximity checks flagged')
 json.dump(actions,open('work/tmp/actions.json','w'))
if __name__=='__main__':
 exec(open('hand.py').read())
 done()
