import pcbnew as k,json,sys
b=k.LoadBoard('out/c1.kicad_pcb')
def xy(pt):return [round(pt.x/1e6-100,5),round(pt.y/1e6-90,5)]
d={}
for t in b.GetTracks():
 isVia=t.GetClass()=='PCB_VIA'
 if isVia:
  assert t.GetDrillValue()==150000
  size=t.GetFrontWidth() if hasattr(t,'GetFrontWidth') else t.GetWidth()
  info=[t.GetNetname(),round(size/1e6,5),'v',*xy(t.GetPosition())]
 else:info=[t.GetNetname(),round(t.GetWidth()/1e6,5),t.GetLayerName(),*xy(t.GetStart()),*xy(t.GetEnd())]
 d[t.m_Uuid.AsString()]=info
json.dump(d,open('logs/actual.json','w'))
s=json.load(open('logs/steps.json'))
expected=[[round(x,5) if isinstance(x,float) else x for x in r] for name,rows in s[:int(sys.argv[1]) if len(sys.argv)>1 else len(s)] for r in rows]
bad={}
for uuid,op in d.items():
 if op in expected:expected.remove(op)
 else:bad[uuid]=op
print(len(d),'copper objects',len(bad),'extra',len(expected),'missing')
json.dump([bad,expected],open('logs/diff.json','w'))
if bad:print(list(bad.values())[:10])
if expected:print(expected[:10])
