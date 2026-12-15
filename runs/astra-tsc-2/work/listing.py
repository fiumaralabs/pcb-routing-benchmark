import json
parts=json.load(open('pins.json'))
seen=set()
for k,f in parts.items():
 print(k, f['value'],f['court'], f['box'], ' '.join((p['net'] or '_').split('/')[-1] for p in f['pads']) if len(f['pads'])<8 else '')
 if f['footprint'] not in seen:
  seen.add(f['footprint'])
  for i,p in enumerate(f['pads']):
   if k=='J20' and i not in (0,1,14,28,42) and i<56:continue
   print(' ',p['number'], p['net'],p['pin'],p['x'],p['y'],p['sx'],p['sy'], p['rotation'],p['shape'],p['radius'],p['drill'],p['layers'][:1])
