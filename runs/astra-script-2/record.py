from capture import snap
import build as B, copper, wiring, sys, json, os
from layout import *
from pathlib import Path
stage=Path("work/filmed.json")
if __name__=='__main__':
    B.load();B.edge()
    for r in place:B.position(r)
    old=json.loads(stage.read_text()) if stage.exists() else []
    steps=json.loads(json.dumps(wiring.fixed()))
    if 'more' in sys.argv:steps+=json.load(open("work/more.json"))
    if 'final' in sys.argv:steps+=json.load(open("work/stitch.json"))
    assert len(steps)>=len(old)
    changed=0
    for i,prev in enumerate(old):
        chosen=steps[i]
        if chosen!=prev:changed+=1
        copper.add(chosen['items'])
    if len(sys.argv)>1 and sys.argv[1] not in ('more','final','pour','-'):snap(sys.argv[1],'place')
    if changed: snap(f'Adjust {changed} routed groups after clearance review','route')
    for s in steps[len(old):]:
        copper.add(s['items'])
        snap(s['name'],'route')
    stage.write_text(json.dumps(steps))
    B.save()
