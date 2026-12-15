import pcbnew as p,json
b=p.LoadBoard('out/c1.kicad_pcb');info=json.load(open('rf-fence.json'));ids=set(info['candidate_uuids']);d=json.load(open('drc.json'));bad={i['uuid'] for x in d['violations'] for i in x['items'] if i['uuid'] in ids}
for t in list(b.GetTracks()):
 if t.m_Uuid.AsString() in ids and t.GetNetname()!='GND':bad.add(t.m_Uuid.AsString())
for t in list(b.GetTracks()):
 if t.m_Uuid.AsString() in bad:b.Delete(t)
 elif t.m_Uuid.AsString() in ids:t.SetLocked(True)
info['removed_uuids']=sorted(bad);info['retained_uuids']=sorted(ids-bad);json.dump(info,open('rf-fence.json','w'),indent=2)
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);print('RF ground stitches retained',len(ids-bad),'of',len(ids))
