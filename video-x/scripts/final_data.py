"""Cross-check final scoring and geometry. All displayed means use unrounded inputs."""
import hashlib, json, math, re, statistics
from pathlib import Path

def source_data(verify=False):
    scoring=Path('../scoring')
    def load(f):
        return json.loads((scoring/(f+'.json')).read_text())
    report=(scoring/'RESULTS.md').read_text()
    analysis=load('analysis')
    meta=load('run-meta')
    audit=load('token-audit')
    mapping=load('mapping.secret')['by_id']
    obj=load('objective')['contestants']
    judges={j:load('judge-'+j.lower()) for j in analysis['judges']}
    keys=set(obj)
    assert len(keys)==28 and keys==set(mapping.values())==set(analysis['contestants'])==set(audit)==set(meta['tokens_total_incl_cached'])
    assert keys=={p.parents[1].name for p in Path('../runs').glob('*/out/c1.kicad_pcb')}
    assert all(set(j['ranking'])==set(mapping) and len(j['ranking'])==28 for j in judges.values())
    assert 'predated the added instruction against background waits' in report
    spec=meta['stackup']['all_28_boards']
    count,code,material=re.search(r'(\d+) layers, ([\w-]+), ([\d.]+ mm)',spec).groups()
    stack=dict(count=int(count),code=code,material=material+' FR-4',outer=35,inner=15.2,finish='ENIG')
    tools={'script':'Scripts','mcp':'KiCad MCP','tsc':'tscircuit'}
    models=[]
    runs=[]
    tiles=[]
    winner=analysis['order'][0]
    assert winner=='astra-script-1'
    for m in ['astra','fable','codex','claudemax','claude']:
        config=meta['models'][m]
        label=config['label']+' · '+('reasoning ' if m in ('astra','codex') else 'effort ')+config['reasoning'].split()[0]
        for tool,name in tools.items():
            for n in (1,2):
                k=f'{m}-{tool}-{n}'
                if k not in keys:
                    assert m=='claude' and tool=='tsc'
                    tiles.append(None)
                    continue
                tiles.append(k)
                a=analysis['contestants'][k]
                o=obj[k]
                board=Path('../runs')/k/'out/c1.kicad_pcb'
                raw=board.read_bytes()
                sha=hashlib.sha256(raw).hexdigest()
                assert sha==o['submission']['board_sha256']
                header=raw.split(b'(dielectric_constraints')[0]
                assert b'(copper_finish "ENIG")' in header and b'(material "FR4")' in header and b'(thickness 1.6)' in header
                assert re.findall(rb'\(type "copper"\)\s+\(thickness (.*?)\)',header)==[b'0.035']+[b'0.0152']*4+[b'0.035']
                assert o['board']==obj[winner]['board'] and o['board']['copper_layers']==stack['count']
                g=json.loads(Path('geometry-final',k+'.json').read_text())
                assert len(g['footprints'])==o['footprints']['total']==78 and g['outline']
                assert len(g['vias'])==a['vias']==o['routing']['via_count']
                assert len(g['tracks'])==o['routing']['segments'] and a['track']==o['routing']['track_length_mm']
                assert abs(sum(t['length'] for t in g['tracks'])-a['track'])<.01
                rf=o['rf']['nets'].values()
                assert math.isclose(sum(t['length_mm'] for t in rf),a['rf']) and sum(t['vias'] for t in rf)==a['rfvias']
                assert a['model']==m and a['tool']==tool and a['id']==o['id'] and mapping[o['id']]==k
                ranks={j:d['ranking'].index(o['id'])+1 for j,d in judges.items()}
                assert list(ranks.values())==a['ranks'] and statistics.mean(a['ranks'])==a['rank']
                drc=o['drc_baseline']
                assert [a[f] for f in ('opens','errors','warnings','parity')]==[drc[f] for f in ('unconnected','errors','warnings','parity')]
                assert a['complete']==(a['opens']==a['errors']==a['parity']==0)
                assert a['total']==meta['tokens_total_incl_cached'][k]==audit[k]['usage']['total_tokens']
                assert a['minutes']==o['wall_clock_seconds']/60
                assert f"| {k} | {a['id']} | {'yes' if a['complete'] else 'no'} | {a['opens']}/{a['errors']}/{a['warnings']} |" in report
                runs.append(dict(key=k,id=a['id'],model=m,tool=name,run=n,seconds=o['wall_clock_seconds'],minutes=a['minutes'],
                    tokens=a['total'],done=bool(a['complete']),errors=a['errors'],opens=a['opens'],warnings=a['warnings'],parity=a['parity'],
                    vias=a['vias'],mm=a['track'],rf=a['rf'],rfVias=a['rfvias'],ranks=ranks,rank=a['rank'],sha256=sha))
        common=[r for r in runs if r['model']==m and r['tool']!='tscircuit']
        means=analysis['models_on_script_and_mcp'][m]['means']
        assert len(common)==4
        for key,metric in [('rank','rank'),('tokens','total'),('minutes','minutes')]:
            assert math.isclose(statistics.mean(r[key] for r in common),means[metric])
        tokensM=f"{means['total']/1e6:.2f}"
        mins=f"{means['minutes']:.1f}"
        rank=f"{means['rank']:.2f}"
        assert any(row.startswith(f'| {m} | 4/4 | {rank} |') and row.endswith(f'| {mins} | {tokensM} |') for row in report.splitlines())
        models.append(dict(key=m,label=label,n=4,rank=means['rank'],tokens=means['total'],minutes=means['minutes'],
                           display=dict(rank=rank,tokensM=tokensM,minutes=mins)))
    summary=[]
    for tool,name in tools.items():
        stats=analysis['tools_all_observed'][tool]
        selected=[r for r in runs if r['tool']==name]
        assert stats['n']==len(selected) and stats['complete']==sum(r['done'] for r in selected)
        summary.append(dict(label=name,done=stats['complete'],n=stats['n'],rank=stats['means']['rank']))
    assert len(tiles)==30 and len(runs)==28 and sum(r['done'] for r in runs)==23
    assert list(runs[0]['ranks'].values())==[1,1] and runs[0]['key']==winner
    a=obj[winner]
    payload=dict(models=models,comparison='Scripts and KiCad MCP only, two runs each',tools=summary,runs=runs,tiles=tiles,winner=winner,
        parts=a['footprints']['total'],board=a['board'],stack=stack,castellations=sum(p['drill_mm'][0]>0 for p in a['j20']['input_pads']),
        layers=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu'],repeatRankGap=analysis['median_within_arm_ranges']['rank'],
        judges=analysis['judges'],tokenBasis='Includes cached input and output',animation='Reconstructed from final geometry. Timing proportional to wall seconds.')
    content=json.dumps(payload,indent=2,ensure_ascii=False)+'\n'
    path=Path('data-final.json')
    if verify: assert path.read_text()==content
    else: path.write_text(content)
    return payload

if __name__=='__main__':
    print(source_data()['models'])
