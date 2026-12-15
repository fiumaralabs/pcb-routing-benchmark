"""Read-only KiCad connectivity check on the imported tscircuit result."""
import json,sys,collections,pcbnew as k
from pathlib import Path
src=json.load(open('design.json'))
pid={p['uuid']:p['id'] for f in src['components'].values() for p in f['pads']}
board=k.LoadBoard(sys.argv[2] if len(sys.argv)>2 else 'out/c1.kicad_pcb')
board.BuildConnectivity()
graph=board.GetConnectivity()
groups=collections.defaultdict(list)
seen=set()
for item in [p for f in board.GetFootprints() for p in f.Pads() if p.GetNetname()]+[p for p in board.GetTracks() if isinstance(p,k.PCB_VIA)]:
    if item.m_Uuid.AsString() in seen: continue
    ids,via=set(),set()
    for q in [item]+list(graph.GetConnectedItems(item)):
        uid=q.m_Uuid.AsString()
        seen.add(uid)
        if uid in pid:ids.add(pid[uid])
        if q.Type()==k.PCB_VIA_T:
            pos=q.GetPosition()
            via.add((round(pos.x/1e6-100,6),round(100-pos.y/1e6,6)))
    groups[item.GetNetname()].append(dict(ids=sorted(ids),via=sorted(via)))
for n,gs in groups.items():
    gs.sort(key=lambda g:(not any(p.startswith('J20.') for p in g['ids']),-len(g['ids'])))
    if len(gs)>1:
        print(n,len(gs),' | '.join((' '.join(x.split('#')[0] for x in g['ids']) if len(g['ids'])<14 else str(len(g['ids']))+' pads')+' +'+str(len(g['via'])) for g in gs))
print('KiCad ratsnest',graph.GetUnconnectedCount(False),'island pairs',sum(len(g)-1 for g in groups.values()))
Path(sys.argv[1] if len(sys.argv)>1 else 'tmp/islands.json').write_text(json.dumps(groups))
