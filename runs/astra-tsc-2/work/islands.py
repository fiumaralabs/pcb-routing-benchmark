import pcbnew as k,json,sys
b=k.LoadBoard(sys.argv[1] if len(sys.argv)>1 else 'out/c1.kicad_pcb')
b.BuildConnectivity()
c=b.GetConnectivity()
pins=json.load(open('pins.json'))
mapid={p['uuid']:p['id'] for f in pins.values() for p in f['pads']}
seen=set()
gr={}
for fp in b.GetFootprints():
 for pad in fp.Pads():
  if not pad.GetNetname() or pad.GetNetname().startswith('unconnected-'):continue
  pid=mapid[pad.m_Uuid.AsString()]
  if pid in seen:continue
  pads=sorted(set([pid]+[mapid[d.m_Uuid.AsString()] for d in c.GetConnectedItems(pad) if d.m_Uuid.AsString() in mapid]))
  seen.update(pads)
  gr.setdefault(pad.GetNetname(),[]).append(pads)
print(json.dumps({net:sorted(groups,key=len,reverse=True) for net,groups in gr.items() if len(groups)>1},indent=1))
