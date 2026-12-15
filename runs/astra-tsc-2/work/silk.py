"""Preserve clean original reference legends, suppress colliding legends during export."""
from export import *
def detect(d):
    hidden=set()
    avoid=[]
    for v in d['violations']:
        if not v['type'].startswith('silk'):continue
        refs=[i['description'].split()[-1] for i in v['items'] if 'Reference field of' in i['description']]
        if len(refs)==1:hidden.add(refs[0])
        if len(refs)==2:avoid.append(refs)
    while True:
        import collections
        count=collections.Counter(r for pair in avoid if not hidden.intersection(pair) for r in pair)
        if not count:break
        hidden.add(max(count,key=lambda r:(not r.startswith(('J','U')),count[r],r)))
    return sorted(hidden)
if __name__=='__main__':
    data=read('placement.json')
    data['hide']=detect(read('trials/initial-drc.json'))
    print('Silkscreen suppressed on',len(data['hide']),'retained on',set(footprints)-set(data['hide']))
    Path('placement.json').write_text(json.dumps(data,indent=1))
    convert(data)
