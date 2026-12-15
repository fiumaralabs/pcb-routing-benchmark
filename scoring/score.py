#!/usr/bin/env python3
"""Identical, read-only KiCad submission measurements and anonymous evidence.

Run with KiCad's bundled Python. All generated files stay in scoring/.
The prepare command deliberately prints anonymous IDs only.
"""
import argparse
import collections
import concurrent.futures
import datetime as dt
import hashlib
import html
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import sys
import traceback

S = Path(__file__).resolve().parent
R = S.parent
sys.path.insert(0, str(R / 'scoring-v3/deps'))
import pcbnew as pcb
import wx
from shapely.geometry import Polygon, LineString, Point, GeometryCollection
from shapely.ops import unary_union
from PIL import Image, ImageDraw

# The fixed 40 px/mm exports of the supplied parked board exceed Pillow's default.
Image.MAX_IMAGE_PIXELS = 250_000_000

INPUT = R / 'input/hardware/c1'
LIB = R / 'input/hardware/lib/footprints/fiumaralabs.pretty'
NAMES = sorted(p.name for p in (R/'runs').iterdir() if p.is_dir())
IDS=list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')+['AA','AB']
assert len(NAMES)==len(IDS)
EXCLUDED = 'all organiser-invalid attempts under invalid/'
LAYERS = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
PX_MM = 40
APP = None


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')


def read(path):
    return json.loads(path.read_text())


def sexp(text):
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|[^\s()]+|[()]', text)
    stack, result = [], []
    for token in tokens:
        if token == '(':
            new = []
            (stack[-1] if stack else result).append(new)
            stack.append(new)
        elif token == ')':
            stack.pop()
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    return result[0]


def children(node, key):
    return [v for v in node if isinstance(v, list) and v and v[0] == key]


def child(node, key, default=None):
    found = children(node, key)
    return found[0] if found else default


def value(node, key, default=''):
    v = child(node, key)
    return v[1] if v and len(v) > 1 else default


def mm(v):
    return float(v) / 1e6


def xy(v):
    return (mm(v.x), mm(v.y))


def poly(ps):
    polygons = []
    def coords(chain):
        return [xy(chain.CPoint(i)) for i in range(chain.PointCount())]
    for i in range(ps.OutlineCount()):
        ring = coords(ps.COutline(i))
        if len(ring) < 3:
            continue
        holes = [coords(ps.CHole(i, j)) for j in range(ps.HoleCount(i))]
        g = Polygon(ring, holes)
        if not g.is_valid:
            g = g.buffer(0)
        polygons.append(g)
    return unary_union(polygons) if polygons else GeometryCollection()


def padpoly(p, layer):
    ps = pcb.SHAPE_POLY_SET()
    p.TransformShapeToPolygon(ps, layer, 0, pcb.FromMM(.002), pcb.ERROR_INSIDE)
    return poly(ps)


def pad_signature(p, nets=False):
    local = p.GetFPRelativePosition()
    d = dict(number=p.GetNumber(), position_mm=[round(v, 5) for v in xy(local)],
             size_mm=xy(p.GetSize()), drill_mm=xy(p.GetDrillSize()),
             shape=int(p.GetShape()), attribute=int(p.GetAttribute()),
             orientation_deg=round(p.GetFPRelativeOrientation().AsDegrees() % 360, 5),
             layers=list(p.GetLayerSet().Seq()), offset_mm=xy(p.GetOffset()),
             roundrect_ratio=round(p.GetRoundRectRadiusRatio(), 8),
             chamfer_ratio=round(p.GetChamferRectRatio(), 8))
    if p.GetShape() == pcb.PAD_SHAPE_CUSTOM:
        d['custom_polygon'] = poly(p.GetCustomShapeAsPolygon()).wkt
    if nets:
        d['net'] = p.GetNetname()
    return d


def signatures(f, nets=False):
    return sorted([pad_signature(p, nets) for p in f.Pads()], key=lambda v: json.dumps(v, sort_keys=True))


def delta(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for key in sorted(set(a) | set(b)):
            out += delta(a.get(key), b.get(key), f'{path}.{key}'.lstrip('.'))
        return out
    return [] if a == b else [{'field': path, 'input': a, 'submitted': b}]


def netlist():
    root = sexp((INPUT / 'c1.net').read_text())
    nets, pins = {}, {}
    for n in children(child(root, 'nets'), 'net'):
        name = value(n, 'name')
        nets[name] = []
        for p in children(n, 'node'):
            entry = {key: value(p, key) for key in ['ref', 'pin', 'pinfunction', 'pintype']}
            nets[name].append(entry)
            pins[(entry['ref'], entry['pin'])] = dict(entry, net=name)
    rf = {}
    for ref in ['J1', 'J2', 'J10']:
        start = pins[(ref, '1')]['net']
        visited, pending = set(), [start]
        while pending:
            net = pending.pop()
            if net in visited or net == 'GND':
                continue
            visited.add(net)
            for node in nets[net]:
                if re.match(r'^[RLC]\d+$', node['ref']):
                    others = {p['net'] for (r, _), p in pins.items() if r == node['ref']}
                    if len(others) == 2 and 'GND' not in others:
                        pending.extend(others - visited)
        rf[ref] = {'nets': sorted(visited), 'source_pins': [p for n in sorted(visited)
            for p in nets[n] if p['ref'].startswith('U')]}
    return nets, pins, rf


def run_logged(args, log, timeout=600):
    env = dict(os.environ, TMPDIR=str(S / 'tmp'))
    try:
        p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, timeout=timeout, env=env)
        log.write_text(p.stdout)
        return {'returncode': p.returncode}
    except subprocess.TimeoutExpired as e:
        log.write_text(str(e))
        return {'returncode': None, 'timeout_seconds': timeout}


def drc_summary(path, command):
    if not path.exists():
        return dict(command, available=False)
    d = read(path)
    violations = d.get('violations', [])
    unconnected = d.get('unconnected_items', [])
    parity = d.get('schematic_parity', [])
    return dict(command, available=True, unconnected=len(unconnected),
        errors=sum(v.get('severity') == 'error' for v in violations),
        warnings=sum(v.get('severity') == 'warning' for v in violations),
        errors_by_type=dict(collections.Counter(v['type'] for v in violations if v.get('severity') == 'error')),
        warnings_by_type=dict(collections.Counter(v['type'] for v in violations if v.get('severity') == 'warning')),
        parity=len(parity), parity_by_type=dict(collections.Counter(v['type'] for v in parity)),
        excluded=sum(bool(v.get('excluded', False)) for v in violations + unconnected + parity))


def setup_work(name, ident):
    out = R / 'runs' / name / 'out'
    work = S / 'work' / ident
    work.mkdir(parents=True, exist_ok=True)
    info = {'board_exists': (out / 'c1.kicad_pcb').exists(),
            'project_exists': (out / 'c1.kicad_pro').exists(),
            'schematic_exists': (out / 'c1.kicad_sch').exists()}
    if not info['board_exists']:
        return work, info
    for src in INPUT.glob('*.kicad_sch'):
        shutil.copy2(src, work / src.name)
    shutil.copy2(out / 'c1.kicad_pcb', work / 'c1.kicad_pcb')
    project = out / 'c1.kicad_pro' if info['project_exists'] else INPUT / 'c1.kicad_pro'
    shutil.copy2(project, work / 'c1.kicad_pro')
    if (out / 'c1.kicad_dru').exists():
        shutil.copy2(out / 'c1.kicad_dru', work / 'c1.kicad_dru')
    (work / 'fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "fiumaralabs")(type "KiCad")(uri "' + str(LIB) + '")(options "")(descr "")))\n')
    (work / 'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "fiumaralabs")(type "KiCad")(uri "' + str(R / 'input/hardware/lib/symbols/fiumaralabs.kicad_sym') + '")(options "")(descr "")))\n')
    info['schematic_changes'] = [p.name for p in INPUT.glob('*.kicad_sch')
        if (out / p.name).exists() and p.read_bytes() != (out / p.name).read_bytes()]
    info['board_sha256'] = hashlib.sha256((out / 'c1.kicad_pcb').read_bytes()).hexdigest()
    return work, info


def measure(board, ident, info, base, pins, rf_paths):
    b = pcb.LoadBoard(str(board))
    fs = {f.GetReference(): f for f in b.GetFootprints()}
    pads = [p for f in fs.values() for p in f.Pads()]
    tracks = [t for t in b.GetTracks() if not isinstance(t, pcb.PCB_VIA)]
    vias = [t for t in b.GetTracks() if isinstance(t, pcb.PCB_VIA)]
    layers = [b.GetLayerID(n) for n in LAYERS]
    ps = pcb.SHAPE_POLY_SET()
    valid_outline = b.GetBoardPolygonOutlines(ps, False)
    outline = poly(ps)
    bounds = outline.bounds if not outline.is_empty else None
    area = outline.area if valid_outline else None
    result = dict(id=ident, submission=info, board={
        'outline_valid': bool(valid_outline), 'width_mm': bounds[2]-bounds[0] if bounds else None,
        'height_mm': bounds[3]-bounds[1] if bounds else None, 'area_mm2': area,
        'copper_layers': b.GetCopperLayerCount()},
        footprints={'total': len(fs), 'top': sum(f.GetLayer() == pcb.F_Cu for f in fs.values()),
                    'bottom': sum(f.GetLayer() == pcb.B_Cu for f in fs.values())})
    result['footprints']['missing_references'] = sorted(set(base) - set(fs))
    result['footprints']['extra_references'] = sorted(set(fs) - set(base))
    changes = []
    for ref, f in sorted(fs.items()):
        libname = str(f.GetFPID().GetLibItemName())
        library = pcb.FootprintLoad(str(LIB), libname) if (LIB / (libname + '.kicad_mod')).exists() else None
        original = library or base.get(ref)
        if original is None:
            changes.append({'reference': ref, 'status': 'no baseline found'})
        elif signatures(f) != signatures(original):
            changes.append({'reference': ref, 'library': libname,
                'baseline': 'input library' if library else 'input board',
                'input_pads': signatures(original), 'submitted_pads': signatures(f)})
    result['pad_geometry_changes'] = changes
    j20 = fs.get('J20')
    result['j20'] = {'identical_relative_positions_numbering_nets':
        bool(j20 and signatures(j20, True) == signatures(base['J20'], True)),
        'input_pads': signatures(base['J20'], True),
        'submitted_pads': signatures(j20, True) if j20 else []}
    mismatch = []
    for (ref, number), pin in pins.items():
        found = [p for p in fs[ref].Pads() if p.GetNumber() == number] if ref in fs else []
        if not found or any(p.GetNetname() != pin['net'] for p in found):
            mismatch.append({'reference': ref, 'pad': number, 'input_net': pin['net'],
                             'submitted_nets': [p.GetNetname() for p in found]})
    result['netlist_pad_mismatches'] = mismatch
    by_layer = {n: sum(mm(t.GetLength()) for t in tracks if t.GetLayer() == l) for n,l in zip(LAYERS,layers)}
    result['routing'] = {'via_count': len(vias), 'via_sizes': dict(collections.Counter(
        f'{mm(v.GetWidth(pcb.F_Cu)):.3f}/{mm(v.GetDrillValue()):.3f} mm' for v in vias)),
        'segments': len(tracks), 'track_length_mm': sum(by_layer.values()),
        'length_mm_per_layer': by_layer, 'zones_per_layer': {
            n: sum(z.IsOnLayer(l) for z in b.Zones()) for n,l in zip(LAYERS,layers)}}
    ground_vias = sum(v.GetNetname() == 'GND' for v in vias)
    result['ground_stitching'] = {'gnd_vias': ground_vias,
        'vias_per_cm2': ground_vias / (area / 100) if area else None,
        'definition': 'All GND-net vias, including functional ground vias; not only dedicated stitching.'}
    gnd = {}
    for layer in layers:
        pieces = [poly(z.GetFilledPolysList(layer)) for z in b.Zones()
                  if z.GetNetname() == 'GND' and z.IsOnLayer(layer) and z.HasFilledPolysForLayer(layer)]
        pieces += [padpoly(p, layer) for p in pads if p.GetNetname() == 'GND' and p.IsOnLayer(layer)]
        pieces += [LineString([xy(t.GetStart()), xy(t.GetEnd())]).buffer(mm(t.GetWidth())/2)
                   for t in tracks if t.GetNetname() == 'GND' and t.GetLayer() == layer]
        pieces += [Point(xy(v.GetPosition())).buffer(mm(v.GetWidth(layer))/2)
                   for v in vias if v.GetNetname() == 'GND' and v.IsOnLayer(layer)]
        copper = unary_union(pieces)
        holes = [Point(xy(p.GetPosition())).buffer(mm(max(p.GetDrillSize().x,p.GetDrillSize().y))/2)
                 for p in pads if max(p.GetDrillSize().x,p.GetDrillSize().y) > 0]
        holes += [Point(xy(v.GetPosition())).buffer(mm(v.GetDrillValue())/2) for v in vias if v.IsOnLayer(layer)]
        gnd[layer] = copper.difference(unary_union(holes))
    rf_nets = sorted({n for path in rf_paths.values() for n in path['nets']})
    rf_details = {}
    for name in rf_nets:
        ts = [t for t in tracks if t.GetNetname() == name]
        length = sum(mm(t.GetLength()) for t in ts)
        covered, full_covered, samples = 0., 0., 0
        for t in ts:
            layer = t.GetLayer()
            idx = layers.index(layer)
            next_layer = layers[idx + 1] if idx + 1 < len(layers) else None
            reference = gnd.get(next_layer, GeometryCollection())
            # RF paths here use straight segments. Arcs are sampled below as polylines.
            if isinstance(t, pcb.PCB_ARC):
                center = xy(t.GetCenter()); start = xy(t.GetStart())
                a = math.atan2(start[1]-center[1], start[0]-center[0])
                sweep = t.GetArcAngle().AsRadians()
                radius = math.dist(center,start)
                count = max(2, math.ceil(mm(t.GetLength())/.01))
                points = [(center[0]+radius*math.cos(a+sweep*i/count),center[1]+radius*math.sin(a+sweep*i/count)) for i in range(count+1)]
                line = LineString(points)
            else:
                line = LineString([xy(t.GetStart()), xy(t.GetEnd())])
            covered += line.intersection(reference).length
            full_covered += line.intersection(reference.buffer(-mm(t.GetWidth())/2)).length
            samples += 1
        rf_details[name] = {'vias': sum(v.GetNetname() == name for v in vias),
            'length_mm': length, 'segments': len(ts), 'widths_mm': sorted({mm(t.GetWidth()) for t in ts}),
            'length_mm_per_layer': {n:sum(mm(t.GetLength()) for t in ts if t.GetLayer()==l) for n,l in zip(LAYERS,layers)},
            'gnd_reference_centerline_pct': 100*covered/length if length else None,
            'gnd_reference_full_width_pct': 100*full_covered/length if length else None}
    result['rf'] = {'paths': rf_paths, 'nets': rf_details,
        'method': 'Intersect routed RF centerlines with saved filled GND copper on the next deeper stack layer. Includes GND tracks/pads/vias and subtracts drills. Full-width check erodes GND by half trace width. B.Cu has no next deeper layer. No refill. These percentages do not establish impedance or connected source-to-connector paths.'}
    caps = []
    for ref, f in sorted(fs.items()):
        if not re.match(r'^C\d+$', ref) or not any(p.GetNetname() == 'GND' for p in f.Pads()):
            continue
        for p in f.Pads():
            if not p.GetNetname() or p.GetNetname() == 'GND':
                continue
            candidates = []
            for (r,n), pin in pins.items():
                if r.startswith('U') and pin['net'] == p.GetNetname() and pin['pintype'].split('+')[0] in ['power_in','power_out'] and r in fs:
                    for q in fs[r].Pads():
                        if q.GetNumber() == n and q.GetNetname() == p.GetNetname():
                            candidates.append((math.dist(xy(p.GetPosition()),xy(q.GetPosition())),r,n,pin['pinfunction']))
            nearest = min(candidates) if candidates else None
            caps.append({'reference':ref,'pad':p.GetNumber(),'net':p.GetNetname(),
                'distance_mm':nearest[0] if nearest else None,'nearest_ic':nearest[1] if nearest else None,
                'nearest_pin':nearest[2] if nearest else None,'pin_function':nearest[3] if nearest else None,
                'status':'matched' if nearest else 'no IC power pin on this net'})
    distances = [c['distance_mm'] for c in caps if c['distance_mm'] is not None]
    result['decoupling'] = {'capacitors':caps,'matched_count':len(distances),
        'unmatched_count':len(caps)-len(distances),'median_mm':statistics.median(distances) if distances else None,
        'max_mm':max(distances) if distances else None,
        'method':'Straight-line pad-center distance to nearest U-reference pin typed power_in or power_out in input netlist on the same net. RF/other shunt caps without such pins remain listed as unmatched. Not routed loop inductance.'}
    courts = {}
    missing_courts = []
    for ref,f in fs.items():
        if ref == 'J20':
            continue
        f.BuildCourtyardCaches()
        g = poly(f.GetCourtyard(pcb.F_CrtYd if f.GetLayer() == pcb.F_Cu else pcb.B_CrtYd))
        if g.is_empty:
            missing_courts.append(ref)
        else:
            courts[ref] = g
    overlaps = []
    refs = sorted(courts)
    for i,a in enumerate(refs):
        for c in refs[i+1:]:
            if fs[a].GetLayer() != fs[c].GetLayer():
                continue
            overlap = courts[a].intersection(courts[c]).area
            if overlap > 1e-6:
                overlaps.append({'references':[a,c],'overlap_mm2':overlap})
    # J20 also has underside-only interior ground lands. They are not castellations.
    cast = unary_union([padpoly(p, pcb.F_Cu) for p in j20.Pads() if p.IsOnLayer(pcb.F_Cu)]) if j20 else GeometryCollection()
    near = []
    for ref,g in courts.items():
        distance = g.distance(cast)
        if distance < .5 - 1e-6:
            near.append({'reference':ref,'courtyard_to_castellation_mm':distance,
                         'copper_overlap_mm2':g.intersection(cast).area})
    result['placement_checks'] = {'courtyard_overlaps':overlaps,'missing_courtyards':missing_courts,
        'within_0_5mm_castellation':near,
        'method':'Geometric courtyard intersections, excluding J20. Castellation distance uses part courtyard to J20 top copper only; underside-only interior ground lands are excluded. This is a conservative assembly envelope proxy for body clearance.'}
    return result


def timing_and_frames(name):
    logs = {}
    for which in ['start','end']:
        path = R / 'logs' / f'{name}.{which}.json'
        logs[which] = read(path) if path.exists() else None
    def timestamp(data):
        if data is None: return None
        if isinstance(data, (int,float)) and data > 1e9: return float(data)/1000 if data>1e12 else float(data)
        if isinstance(data,str):
            try: return dt.datetime.fromisoformat(data.replace('Z','+00:00')).timestamp()
            except ValueError: return None
        if isinstance(data,dict):
            for k in ['timestamp','time','started_at','ended_at','start','end','utc','epoch','ts']:
                if k in data:
                    v = timestamp(data[k])
                    if v is not None: return v
            for v in data.values():
                t = timestamp(v)
                if t is not None: return t
        return None
    start,end = timestamp(logs['start']),timestamp(logs['end'])
    frames = R / 'runs' / name / 'frames'
    files = list(frames.iterdir()) if frames.exists() else []
    images = [p for p in files if p.suffix.lower() in ['.svg','.png','.jpg','.jpeg']]
    logfile = frames / 'log.jsonl'
    entries, invalid = [], 0
    if logfile.exists():
        for line in logfile.read_text().splitlines():
            if not line.strip(): continue
            try: entries.append(json.loads(line))
            except json.JSONDecodeError: invalid += 1
    return {'wall_clock_seconds':end-start if start is not None and end is not None else None,
            'timing_logs':logs,'frames':{'directory_exists':frames.exists(),'image_count':len(images),
            'file_count':len(files),'by_extension':dict(collections.Counter(p.suffix for p in images)),
            'log_exists':logfile.exists(),'valid_lines':len(entries),'invalid_lines':invalid,
            'reconstructed_lines':sum(bool(e.get('reconstructed')) for e in entries),
            'phases':dict(collections.Counter(str(e.get('phase','missing')) for e in entries)),
            'last_entry':entries[-1] if entries else None}}


def render(ident, work, present):
    dest = S / 'blind' / ident
    dest.mkdir(parents=True,exist_ok=True)
    if not present:
        im = Image.new('RGB',(1400,1320),'#20252b')
        ImageDraw.Draw(im).text((80,80),'No submitted out/c1.kicad_pcb',fill='white')
        for name in ['combined','top3d']+LAYERS:
            im.save(dest / f'{name}.png')
        return {'available':False,'reason':'missing submitted board'}
    import cairosvg
    status = {}
    board = work / 'c1.kicad_pcb'
    # Render a copy with identical input-library 3D models for every unchanged footprint.
    rb = pcb.LoadBoard(str(board))
    baseline_render = pcb.LoadBoard(str(INPUT/'c1.kicad_pcb'))
    baseline_models = {f.GetReference(): f for f in baseline_render.GetFootprints()}
    for f in rb.GetFootprints():
        f.Models().clear()
        original = baseline_models.get(f.GetReference())
        if original:
            for m in original.Models():
                f.Models().append(m)
        for model in f.Models():
            original = Path(str(model.m_Filename))
            candidates = list((R / 'input/hardware').rglob(original.name))
            if candidates:
                model.m_Filename = str(candidates[0])
    render_board = work / 'render.kicad_pcb'
    pcb.SaveBoard(str(render_board), rb)
    for name, layerlist in [(n,n+',Edge.Cuts,F.Fab') for n in LAYERS]:
        svg = work / f'{name}.svg'
        status[name] = run_logged(['kicad-cli','pcb','export','svg','--layers',layerlist,
            '--mode-single','--fit-page-to-board','--exclude-drawing-sheet','--output',str(svg),str(render_board)],work/f'{name}-export.log')
        if svg.exists():
            text = svg.read_text()
            # Avoid any provenance in public files; SVG sources stay outside blind/.
            cairosvg.svg2png(bytestring=text.encode(),write_to=str(dest/f'{name}.png'),dpi=PX_MM*25.4)
            with Image.open(dest/f'{name}.png') as im:
                background=Image.new('RGBA',im.size,'#16191d');background.alpha_composite(im.convert('RGBA'))
                background.convert('RGB').save(dest/f'{name}.png')
            svg.unlink()
            status[name]['pixels_per_mm'] = PX_MM
    status['top3d'] = run_logged(['kicad-cli','pcb','render','--width','1600','--height','1500',
        '--side','top','--background','opaque','--quality','high','--output',str(dest/'top3d.png'),str(render_board)],work/'top3d.log',600)
    if (dest/'top3d.png').exists():
        with Image.open(dest/'top3d.png') as im:
            im.convert('RGB').save(dest/'top3d.png')
    combined_overview(rb, dest/'combined.png')
    status['combined']={'pixels_per_mm':PX_MM}
    status['combined']['method'] = 'All six copper layers, translucent saved zone fills, opaque tracks and front pads, courtyard outlines and reference labels. Fixed palette and 40 px/mm.'
    for n in ['combined','top3d']+LAYERS:
        file=dest/(n+'.png')
        with Image.open(file) as im:
            im.convert('RGB').quantize(colors=256 if n in ['top3d','combined'] else 64, dither=Image.Dither.NONE).save(file)
    contact_sheet(dest)
    return status


def contact_sheet(dest):
    names=['combined','top3d','F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
    sheet=Image.new('RGB',(1280,1050),'#10151d');draw=ImageDraw.Draw(sheet)
    for i,name in enumerate(names):
        with Image.open(dest/(name+'.png')) as im:
            im.thumbnail((635,590) if i<2 else (315,200))
            x=(i%2)*640+(640-im.width)//2 if i<2 else ((i-2)%3)*426+(426-im.width)//2
            y=24 if i<2 else 640+((i-2)//3)*205
            sheet.paste(im,(x,y))
            draw.text((x-60 if i>=2 else x, y if i>=2 else 5),dest.name+' / '+name,fill='white')
    sheet.quantize(colors=192,dither=Image.Dither.NONE).save(dest/'contact.png')


def combined_overview(b, path):
    """Show all routed layers without an opaque ground plane hiding the routes."""
    import cairosvg
    outlines=pcb.SHAPE_POLY_SET();b.GetBoardPolygonOutlines(outlines,False)
    board=poly(outlines)
    if board.is_empty:
        box=b.GetBoundingBox()
        x0,y0=xy(box.GetPosition())
        x1=x0+mm(box.GetWidth());y1=y0+mm(box.GetHeight())
    else:
        x0,y0,x1,y1=board.bounds
    margin=.6;x0-=margin;y0-=margin;x1+=margin;y1+=margin
    palette={'F.Cu':'#ff716c','In1.Cu':'#d7c65a','In2.Cu':'#6bd18e','In3.Cu':'#ce86e1','In4.Cu':'#e5a060','B.Cu':'#65a8f3'}
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{(x1-x0)*PX_MM}" height="{(y1-y0)*PX_MM}" viewBox="{x0} {y0} {x1-x0} {y1-y0}">',
         f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#141b23"/>']
    def pathdata(g):
        parts=[]
        if g.is_empty:return ''
        geoms=[g] if g.geom_type=='Polygon' else list(g.geoms)
        for p in geoms:
            if p.geom_type!='Polygon':continue
            for ring in [p.exterior]+list(p.interiors):
                parts.append('M '+' L '.join(f'{x:.5f},{y:.5f}' for x,y in ring.coords)+' Z')
        return ' '.join(parts)
    def shape(g,attrs):
        svg.append(f'<path d="{pathdata(g)}" fill-rule="evenodd" {attrs}/>')
    for name in reversed(LAYERS):
        layer=b.GetLayerID(name);color=palette[name]
        for z in b.Zones():
            if z.IsOnLayer(layer) and z.HasFilledPolysForLayer(layer):
                shape(poly(z.GetFilledPolysList(layer)),f'fill="{color}" fill-opacity="0.045"')
    for name in reversed(LAYERS):
        layer=b.GetLayerID(name);color=palette[name]
        for t in b.GetTracks():
            if isinstance(t,pcb.PCB_VIA) or t.GetLayer()!=layer:continue
            a=xy(t.GetStart());z=xy(t.GetEnd())
            if isinstance(t,pcb.PCB_ARC):
                center=xy(t.GetCenter());radius=math.dist(center,a)
                angle=math.atan2(a[1]-center[1],a[0]-center[0]);sweep=t.GetArcAngle().AsRadians()
                points=[(center[0]+radius*math.cos(angle+sweep*i/100),center[1]+radius*math.sin(angle+sweep*i/100)) for i in range(101)]
            else:points=[a,z]
            coords=' '.join(f'{x},{y}' for x,y in points)
            svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{mm(t.GetWidth())}" stroke-linejoin="round" stroke-linecap="round"/>')
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(pcb.F_Cu):shape(padpoly(p,pcb.F_Cu),'fill="#e3c682" fill-opacity="0.9"')
        if f.GetReference()!='J20':
            f.BuildCourtyardCaches()
            shape(poly(f.GetCourtyard(pcb.F_CrtYd)),'fill="none" stroke="#b6c1cd" stroke-opacity="0.65" stroke-width="0.025"')
    for t in b.GetTracks():
        if not isinstance(t,pcb.PCB_VIA):continue
        x,y=xy(t.GetPosition())
        svg.append(f'<circle cx="{x}" cy="{y}" r="{mm(t.GetWidth(pcb.F_Cu))/2}" fill="#d5b97b"/>')
        svg.append(f'<circle cx="{x}" cy="{y}" r="{mm(t.GetDrillValue())/2}" fill="#111722"/>')
    for f in b.GetFootprints():
        for p in f.Pads():
            drill=max(p.GetDrillSize().x,p.GetDrillSize().y)
            if drill:
                x,y=xy(p.GetPosition());svg.append(f'<circle cx="{x}" cy="{y}" r="{mm(drill)/2}" fill="#111722"/>')
    shape(board,'fill="none" stroke="#ffffff" stroke-width="0.06"')
    for f in b.GetFootprints():
        ref=f.GetReference()
        if ref=='J20':continue
        x,y=xy(f.GetPosition());size=.65 if ref.startswith(('U','J')) else .38
        svg.append(f'<text x="{x}" y="{y}" text-anchor="middle" dominant-baseline="central" font-family="sans-serif" font-size="{size}" fill="#ffffff" stroke="#10151e" stroke-width="0.10" paint-order="stroke">{html.escape(ref)}</text>')
    svg.append('</svg>')
    cairosvg.svg2png(bytestring=''.join(svg).encode(),write_to=str(path))
    with Image.open(path) as im:im.convert('RGB').save(path)


def prepare(only=None):
    global APP
    (S/'tmp').mkdir(exist_ok=True)
    mapping_file = S/'mapping.secret.json'
    if mapping_file.exists():
        mapping = read(mapping_file)
    else:
        seed = int.from_bytes(os.urandom(8),'big')
        names = NAMES.copy();random.Random(seed).shuffle(names)
        mapping = {'seed':seed,'by_id':dict(zip(IDS,names)),
                   'excluded':{'directories':sorted(p.name for p in (R/'invalid').iterdir() if p.is_dir()), 'reason':'Invalid attempts, including organiser setup failures and network outages. Excluded from scores, denominators and timing.'}}
        dump(mapping_file,mapping)
    assert set(NAMES)==set(mapping['by_id'].values())
    if not only:
        def execute(i):
            if (S/'work'/i/'result.json').exists():return
            with open(S/'tmp'/(i+'.log'),'w') as log:
                subprocess.run([sys.executable,__file__,'worker',i],stdout=log,stderr=subprocess.STDOUT,check=True)
            print(i,'ready',flush=True)
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(execute,IDS))
        results={n:read(S/'work'/i/'result.json') for i,n in mapping['by_id'].items()}
        dump(S/'objective.json',{'methodology':methodology(),'excluded':mapping['excluded'],'contestants':results})
        objective_md(results,mapping)
        return
    APP=wx.App(False)
    baseline_board=pcb.LoadBoard(str(INPUT/'c1.kicad_pcb'))
    base={f.GetReference():f for f in baseline_board.GetFootprints()}
    basepro=read(INPUT/'c1.kicad_pro')
    _,pins,rf_paths=netlist()
    all_results={}
    for ident,name in mapping['by_id'].items():
        if ident!=only:continue
        print(f'{ident}: measuring',flush=True)
        dest=S/'blind'/ident;dest.mkdir(parents=True,exist_ok=True)
        work,info=setup_work(name,ident)
        if info['board_exists']:
            result=measure(work/'c1.kicad_pcb',ident,info,base,pins,rf_paths)
            project=read(work/'c1.kicad_pro')
            ds=project.get('board',{}).get('design_settings',{})
            bs=basepro['board']['design_settings']
            changes=delta(bs.get('rule_severities',{}),ds.get('rule_severities',{}))
            severity_rank={'ignore':0,'warning':1,'error':2}
            for c in changes:
                c['loosened']=severity_rank.get(c['submitted'],-1)<severity_rank.get(c['input'],-1) if c['submitted'] is not None else None
            result['rules']={'severity_changes':changes,
                'design_rule_changes':delta(bs.get('rules',{}),ds.get('rules',{})),
                'net_settings_changes':delta(basepro.get('net_settings'),project.get('net_settings')),
                'drc_exclusions':ds.get('drc_exclusions',[]),
                'custom_rules_changed': ((work/'c1.kicad_dru').read_text() if (work/'c1.kicad_dru').exists() else None) != ((INPUT/'c1.kicad_dru').read_text() if (INPUT/'c1.kicad_dru').exists() else None)}
            args=['kicad-cli','pcb','drc','--severity-all','--schematic-parity','--format','json']
            command=run_logged(args+['--output',str(work/'drc-submitted.json'),str(work/'c1.kicad_pcb')],work/'drc-submitted.log')
            result['drc_submitted']=drc_summary(work/'drc-submitted.json',command)
            # A second check restores input severities, numeric constraints, netclasses and exclusions.
            # The submitted PCB is unchanged, and the authoritative input schematic is used for both.
            shutil.copy2(work/'c1.kicad_pro',work/'submitted-project.json')
            shutil.copy2(INPUT/'c1.kicad_pro',work/'c1.kicad_pro')
            if (work/'c1.kicad_dru').exists():
                (work/'c1.kicad_dru').rename(work/'submitted-rules.txt')
            if (INPUT/'c1.kicad_dru').exists():
                shutil.copy2(INPUT/'c1.kicad_dru',work/'c1.kicad_dru')
            command=run_logged(args+['--output',str(work/'drc-baseline.json'),str(work/'c1.kicad_pcb')],work/'drc-baseline.log')
            result['drc_baseline']=drc_summary(work/'drc-baseline.json',command)
            d=result['drc_baseline']
            result['status']='complete' if d.get('available') and d['unconnected']==0 and d['errors']==0 and d['parity']==0 else 'not complete'
            result['render']=render(ident,work,True)
        else:
            result={'id':ident,'submission':info,'status':'missing board','render':render(ident,work,False)}
        result.update(timing_and_frames(name))
        all_results[name]=result
        blind=json.loads(json.dumps(result))
        blind.pop('timing_logs',None)
        blind.pop('frames',None)
        blind['submission'].pop('board_sha256',None)
        if 'j20' in blind:
            blind['j20']['input_pad_count']=len(blind['j20'].pop('input_pads'))
            blind['j20']['submitted_pad_count']=len(blind['j20'].pop('submitted_pads'))
        # Descriptive DRC text and frame logs can contain paths or contestant provenance.
        dump(dest/'metrics.json',{ident:blind})
        for p in work.iterdir():
            if p.name not in ['drc-baseline.json','drc-submitted.json']:p.unlink()
        dump(work/'result.json',result)
        print(f'{ident}: evidence ready',flush=True)



def methodology():
    return {'kicad_version':pcb.GetBuildVersion(),'pixels_per_mm':PX_MM,
        'drc':'kicad-cli pcb drc --severity-all --schematic-parity --format json. Both submitted-project and restored input-project checks. Input schematic and library are authoritative. No zone refill or submitted board edits.',
        'completion':'0 unconnected, 0 errors and 0 schematic parity items under the restored input project. Warnings and other hard requirements are reported separately.',
        'blind':'OS-random seed, shuffled IDs. Judge receives images and metrics keyed only by ID. Mapping and named results are not read by Codex until its judging file is written.',
        'geometry':'Millimetres; board area from Edge.Cuts polygons; track length excludes vias; via size is copper diameter/drill. Pad signatures include local position, orientation, size, drill, layers and shape.',
        'limitations':['Decoupling uses pad-center Euclidean distance, not routed loop area.',
            'Castellation keep-in uses courtyard envelopes, a conservative body-clearance proxy.',
            'RF coverage uses saved GND copper geometry; it does not verify 50-ohm impedance or coplanar gap.',
            'Ground-via density includes every GND via, not only intentional stitching vias.',
            'All 28 named valid attempts are included; missing boards remain incomplete rather than being dropped.']}


def fmt(v, digits=2):
    return 'n/a' if v is None else f'{v:.{digits}f}'


def objective_md(results,mapping):
    lines=['# Objective measurements','',
        'All organiser setup failures under `invalid/` are excluded; only the 28 current `runs/` submissions are scored.','',
        'All measurements are recomputed. Submitted self-reports are not used. Completion uses the restored input project and authoritative input schematic. Detailed per-net, per-capacitor, rule-change and pad-change data are in `objective.json`.','',
        '| Contestant | ID | Status | Unconnected | Errors | Warnings | Parity | Area mm² | Top/bottom | Vias | Track mm | Decap median/max mm | Seconds | Frames / valid log lines |',
        '|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|']
    for name in NAMES:
        r=results[name];d=r.get('drc_baseline',{});b=r.get('board',{});f=r.get('footprints',{});t=r.get('routing',{});c=r.get('decoupling',{});v=r['frames']
        lines.append(f"| {name} | {r['id']} | {r['status']} | {d.get('unconnected','n/a')} | {d.get('errors','n/a')} | {d.get('warnings','n/a')} | {d.get('parity','n/a')} | {fmt(b.get('area_mm2'))} | {f.get('top','n/a')}/{f.get('bottom','n/a')} | {t.get('via_count','n/a')} | {fmt(t.get('track_length_mm'))} | {fmt(c.get('median_mm'))}/{fmt(c.get('max_mm'))} | {fmt(r['wall_clock_seconds'])} | {v['image_count']} / {v['valid_lines']} |")
    for name in NAMES:
        r=results[name]
        lines+=['',f'## {name}', '', f"Status: {r['status']}. Blind ID: {r['id']}."]
        if 'drc_baseline' not in r: continue
        lines += ['', '```json',json.dumps({k:r[k] for k in ['drc_submitted','drc_baseline','rules','routing','ground_stitching','placement_checks']},indent=2),'```','',
            'Pad geometry changes: '+(', '.join(v['reference'] for v in r['pad_geometry_changes']) or 'none')+'.',
            'J20 identical: '+str(r['j20']['identical_relative_positions_numbering_nets'])+'.',
            'Netlist pad mismatches: '+str(len(r['netlist_pad_mismatches']))+'.','',
            '| RF net | Vias | Length mm | Widths mm | Layers | GND below centerline/full width % |','|---|---:|---:|---|---|---|']
        for n,v in r['rf']['nets'].items():
            lines.append(f"| {n} | {v['vias']} | {fmt(v['length_mm'])} | {v['widths_mm']} | {', '.join(k for k,l in v['length_mm_per_layer'].items() if l)} | {fmt(v['gnd_reference_centerline_pct'])}/{fmt(v['gnd_reference_full_width_pct'])} |")
        lines+=['','| Capacitor | Net | Nearest IC pin | Distance mm |','|---|---|---|---:|']
        for c in r['decoupling']['capacitors']:
            lines.append(f"| {c['reference']} | {c['net']} | {c['nearest_ic'] or 'no power pin'} {c['nearest_pin'] or ''} | {fmt(c['distance_mm'])} |")
    lines+=['','## Method and limitations','','```json',json.dumps(methodology(),indent=2),'```']
    (S/'objective.md').write_text('\n'.join(lines)+'\n')


def supplement():
    """Resolve conservative courtyard flags after preserving both blind judgments."""
    global APP
    APP=wx.App(False)
    obj=read(S/'objective.json')
    for name,r in obj['contestants'].items():
        if not r['submission']['board_exists']:continue
        b=pcb.LoadBoard(str(R/'runs'/name/'out/c1.kicad_pcb'))
        fs={f.GetReference():f for f in b.GetFootprints()}
        cast=unary_union([padpoly(p,pcb.F_Cu) for p in fs['J20'].Pads() if p.IsOnLayer(pcb.F_Cu)])
        distances=[]
        for ref,f in sorted(fs.items()):
            if ref=='J20':continue
            ps=pcb.SHAPE_POLY_SET()
            f.TransformFPShapesToPolySet(ps,pcb.F_Fab,0,pcb.FromMM(.002),pcb.ERROR_INSIDE,False,True)
            fab=poly(ps)
            pads=unary_union([padpoly(p,pcb.F_Cu) for p in f.Pads() if p.IsOnLayer(pcb.F_Cu)])
            envelope=unary_union([fab,pads]).convex_hull
            distances.append({'reference':ref,'fab_and_pad_envelope_to_castellation_mm':envelope.distance(cast),
                'fab_only_to_castellation_mm':fab.convex_hull.distance(cast) if not fab.is_empty else None})
        tracks=[t for t in b.GetTracks() if not isinstance(t,pcb.PCB_VIA)]
        off=[]
        for t in tracks:
            if isinstance(t,pcb.PCB_ARC):continue
            a=t.GetStart();z=t.GetEnd();dx=abs(z.x-a.x);dy=abs(z.y-a.y)
            if min(dx,dy)>1000 and abs(dx-dy)>1000:off.append(t)
        from shapely.strtree import STRtree
        lands=[(ref,p.GetNumber(),padpoly(p,pcb.F_Cu)) for ref,f in fs.items() if ref!='J20'
               for p in f.Pads() if p.IsOnLayer(pcb.F_Cu) and p.GetAttribute()==pcb.PAD_ATTRIB_SMD]
        tree=STRtree([g for ref,n,g in lands])
        drill_hits=[]
        for v in b.GetTracks():
            if not isinstance(v,pcb.PCB_VIA) or not v.IsOnLayer(pcb.F_Cu):continue
            center=Point(xy(v.GetPosition()))
            hole=center.buffer(mm(v.GetDrillValue())/2)
            for k in tree.query(hole,predicate='intersects'):
                ref,num,g=lands[k]
                if g.intersection(hole).area>1e-6:
                    drill_hits.append(dict(ref=ref,pad=num,center_mm=list(center.coords[0]),center_inside=g.contains(center)))
        extra={'collected_after_blind_scores':True,'front_smd_via_drill_overlaps':drill_hits,
            'method':'Distance from convex hull of top copper pads plus F.Fab graphic strokes, excluding text, to J20 top copper. This supplements the conservative courtyard envelope; it is not a vendor 3D body/tolerance measurement. Orthogonal/45-degree check tolerates 0.001 mm endpoint error.',
            'part_distances':distances,
            'parts_within_0_5mm_fab_and_pad_envelope':[d for d in distances if d['fab_and_pad_envelope_to_castellation_mm']<.5-1e-6],
            'non_45_degree_segments':len(off),'non_45_degree_length_mm':sum(mm(t.GetLength()) for t in off),
            'bottom_non_ground_track_length_mm':sum(mm(t.GetLength()) for t in tracks if t.GetLayer()==pcb.B_Cu and t.GetNetname()!='GND')}
        r['supplemental_checks']=extra
        print(name, 'fab/pad keep-in hits',len(extra['parts_within_0_5mm_fab_and_pad_envelope']),'non45',len(off),flush=True)
    dump(S/'objective.json',obj)
    dump(S/'post-blind-checks.json',{n:r.get('supplemental_checks') for n,r in obj['contestants'].items()})
    objective_md(obj['contestants'],read(S/'mapping.secret.json'))



if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='worker':prepare(sys.argv[2])
    elif sys.argv[1]=='supplement':supplement()
    elif sys.argv[1]=='report':
        import runpy
        runpy.run_path(str(S/'report.py'),run_name='__main__')
