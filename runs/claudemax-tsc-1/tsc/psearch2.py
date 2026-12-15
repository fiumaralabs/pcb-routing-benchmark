import json, subprocess, itertools, sys
base = json.load(open('runs/vA.json'))
gp = lambda g: {"pcbPack": True, "pcbPackGap": g}
GROUPS = {
  'hostrf': ["U5", "L4", "L5", "L6", "C40", "C41", "C42", "J2"],
  'ble': ["L4", "L5", "L6", "C40", "C41", "C42", "J2"],
  'gnss': ["U10", "J10", "R80", "R81"],
  'dech': ["C31", "C32", "C33", "C34", "C43", "C35", "C36", "C37", "C39", "FB2", "L3"],
}
variants = []
for shift in (9, 11.5):
    for strat in (None, "minimum_sum_distance_to_network", "minimum_closest_sum_squared_distance", "shortest_connection_along_outline"):
        for groups in ((), ('hostrf',), ('gnss',), ('hostrf', 'gnss'), ('ble',)):
            for u5m in ((0, 0.5) if 'hostrf' in groups else (0,)):
                variants.append((shift, strat, groups, u5m))
rows = []
for i, (shift, strat, groups, u5m) in enumerate(variants):
    c = json.loads(json.dumps(base))
    c['groupProps']['routingDisabled'] = True; c['boardProps']['routingDisabled'] = True
    if strat: c['groupProps']['packPlacementStrategy'] = strat
    ig = [{"name": "G0", "members": ["U3"], "props": {}}]
    for g in groups:
        props = gp("0.8mm")
        if strat: props['packPlacementStrategy'] = strat
        ig.append({"name": "G_" + g, "members": GROUPS[g], "props": props})
    c['innerGroups'] = ig
    c['margins'] = {"U3": {"pcbMarginRight": f"{shift}mm"}}
    if u5m: c['margins']['U5'] = {"pcbMarginX": f"{u5m}mm", "pcbMarginY": f"{u5m}mm"}
    name = f"t{i:03d}"
    json.dump(c, open(f'runs/{name}.json', 'w'))
    out = subprocess.run(['bun', 'gen.ts', f'runs/{name}.json', f'runs/{name}.circuit.json'], capture_output=True, text=True).stdout
    head = [l for l in out.splitlines() if l.startswith('{')]
    err = json.loads(head[0])['errors'] if head else -1
    up = subprocess.run(['python3', 'unplaced.py', f'runs/{name}.circuit.json'], capture_output=True, text=True).stdout.strip()
    try: sc = json.loads(subprocess.run(['python3', 'pscore.py', f'runs/{name}.circuit.json'], capture_output=True, text=True).stdout)
    except Exception: print('scorefail', name, flush=True); continue
    ok = err == 0 and up == 'unplaced: []' and sc['overlaps'].startswith('courtyard overlaps: 0') and sc['keepin'].startswith('outside keep-in rect: 0')
    rows.append((ok, sc['rf_total'], sc['dec_median'], sc['ratsnest_noGND'], name, shift, strat, groups, u5m, sc['overlaps'][:40]))
    print(ok, sc['rf_total'], sc['dec_median'], sc['ratsnest_noGND'], name, shift, strat, groups, u5m, sc['overlaps'][:30], flush=True)
