from routing import *
import subprocess
def constraints(n):
 for k,(nn,x,y,l,t,h,b,sh,fr,ba,dr,rd) in P.items():
  mask=63 if dr else 1 if fr else 32
  r=min(h-l,b-t)/2 if sh in [0,2] else rd if sh==4 else 0
  yield 0,mask,l+r,t+r,h-r,b-r,r,.16 if short(nn) in RF else .105,int(n==nn)
 for list_ in actions.values():
  for nn,L,x,y,X,Y,d,dr in list_:
   yield (2 if dr else 1),(63 if dr else 1<<layers.index(L)),x,y,X,Y,d/2,.3 if short(nn) in RF else .103,int(nn==n)
 for l,t,h,b in [(2.94,1.30,6.94,4.45),(26.12,1.25,30.12,4.40),(8.2,25.15,11.35,29.15),(23.95,5.22,26.86,8.0),(24.05,17.92,28.10,20.23),(.22,12.17,4.35,19.65),(.20,22.64,6.4,30.45)]:
  yield 3,1,l,t,h,b,0,0,0
def search(net,start,end,width=.127,src=40,dst=40,via=6.5,bend=.32,penalty=.42,weight=1.029,active=41,save=True,verbose=True):
 n=N[net]
 if isinstance(start,str):src=1
 if isinstance(end,str):dst=1
 params=[width,via,*xy(start),src,*xy(end),dst,active,bend,penalty,weight]
 data='\n'.join(' '.join(map(str,row)) for row in [params,*constraints(n)])+'\n'
 path=json.loads(subprocess.check_output(['./tmp/path'],input=data,text=True))
 if verbose:print(net,path)
 if not path or not save:return path
 step(net+' link '+str(len(actions)))
 for (x,y,z),(X,Y,Z) in zip(path,path[1:]):
  if z==Z:w(net,width,(x,y),(X,Y),l=z)
  else:v(net,(x,y))
 return path
exec(open('hand.py').read())
exec(open('extra.py').read())
done()
