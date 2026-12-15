import re,json
text=open('hardware/c1/c1.net').read();tokens=re.findall(r'"(?:[^"\\]|\\.)*"|\(|\)|[^\s()]+',text);it=iter(tokens)
def parse(first=None):
 t=next(it)if first is None else first
 if t!='(':return json.loads(t)if t.startswith('"')else t
 out=[]
 for t in it:
  if t==')':return out
  out.append(parse(t))
root=parse();nets=next(e[1:]for e in root if isinstance(e,list)and e[0]=='nets');out=[]
for net in nets:
 name=next(e[1]for e in net if isinstance(e,list)and e[0]=='name')
 for n in net:
  if not isinstance(n,list)or n[0]!='node':continue
  attrs={p[0]:p[1]for p in n[1:]};typ=attrs.get('pintype','')
  if attrs['ref'].startswith('U')and (typ in ['power_in','power_out']or attrs.get('pinfunction','').startswith('DEC'))and name!='GND':out.append({**attrs,'net':name})
open('power-pins.json','w').write(json.dumps(out,indent=2));print('IC power pins',len(out))
