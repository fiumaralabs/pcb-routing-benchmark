import json,pathlib,collections
p=pathlib.Path('frames/log.jsonl');original=p.read_text();rows=[json.loads(s) for s in original.splitlines()];counts=collections.Counter(r['frame'] for r in rows)
pathlib.Path('logs/frames-log-before-reindex.jsonl').write_text(original)
sources={n:(p.parent/n).read_bytes() for n in counts}
for i,r in enumerate(rows,1):
 old=r['frame'];new=f'{i:04}.svg'
 if counts[old]>1:
  r['reconstructed']=True;r['reconstruction_note']='Concurrent exports shared 0142.svg; this entry uses the surviving capture, not a distinct original state.'
 if old!=new:r['original_frame']=old
 (p.parent/new).write_bytes(sources[old]);r['frame']=new
p.write_text(''.join(json.dumps(r)+'\n' for r in rows))
print({'frames':len(rows),'reconstructed':sum(r.get('reconstructed',False) for r in rows)})
