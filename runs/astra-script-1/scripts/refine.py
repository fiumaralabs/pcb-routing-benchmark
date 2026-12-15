import os,sys,contextlib
from io import StringIO
with contextlib.redirect_stdout(StringIO()) as buff:from channel import *
inp=buff.getvalue()
names=sys.argv[1:]
for line in inp.splitlines():
 a=line.split()
 if a[0]=='s':
  for n in names:
   if a[1]==n.split(':')[0]:
    layer=n.split(':')[1] if ':' in n else '34'
    print(*a[:6],*['1' if str(l) in layer else '999' for l in [2,3,4]])
 elif a[1] not in [n.split(':')[0] for n in names] or a[2]=='-1':
  print(line)
