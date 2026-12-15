"""delete tracks that DRC reports as dangling (repeat until clean). usage: prune.py drc.json -> prints number removed"""
import pcbnew, sys, json
from lib import *

ids = {i['uuid'] for v in json.load(open(sys.argv[1]))['violations'] if v['type'] in ('track_dangling', 'via_dangling')
       for i in v['items']}
b = pcbnew.LoadBoard(OUT)
n = 0
for t in list(b.GetTracks()):
    if t.m_Uuid.AsString() in ids and not t.IsLocked():
        b.RemoveNative(t); n += 1
fill(b)
b.Save(OUT)
print('pruned', n)
