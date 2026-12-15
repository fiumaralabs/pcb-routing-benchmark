#!/usr/bin/env python3
"""Check the frozen archive and optionally rerun KiCad DRC on temporary copies."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_bytes())


def check(ok, reason):
    if not ok:
        raise SystemExit(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def drc(name):
    with tempfile.TemporaryDirectory(prefix='som-c1-') as tmp:
        target = Path(tmp) / 'hardware'
        shutil.copytree(ROOT / 'input/hardware', target)
        board = target / 'c1/c1.kicad_pcb'
        shutil.copyfile(ROOT / 'runs' / name / 'out/c1.kicad_pcb', board)
        report = Path(tmp) / 'drc.json'
        subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--schematic-parity',
                        '--format', 'json', '-o', str(report), str(board)],
                       check=True, stdout=subprocess.DEVNULL, timeout=180)
        data = json.loads(report.read_bytes())
        return (len(data['unconnected_items']),
                sum(v['severity'] == 'error' for v in data['violations']),
                len(data['schematic_parity']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--drc', action='store_true', help='also run KiCad on the saved copper')
    parser.add_argument('--jobs', default=2, type=int)
    options = parser.parse_args()
    manifest = load('manifest.json')
    scores = load('scoring/objective.json')['contestants']
    geometry = load('scoring/tsc-geometry.json')
    check(len(manifest) == 28 and set(manifest) == set(scores), 'Unexpected run set')
    check(set(geometry) == {n for n in manifest if '-tsc-' in n} and len(geometry) == 8, 'Wrong tsc set')
    for name, hashes in manifest.items():
        check(digest(ROOT / 'runs' / name / 'out/c1.kicad_pcb') == hashes['board_sha256'], name + ': PCB changed')
        check(digest(ROOT / 'briefs' / (name + '.md')) == hashes['brief_sha256'], name + ': prompt changed')
    briefs = {(ROOT / 'briefs' / (n+'.md')).read_text(encoding='utf-8').replace(n, 'RUN') for n in geometry}
    check(len(briefs) == 1, 'tscircuit prompts differ beyond the workdir')
    for name, entry in geometry.items():
        check(digest(ROOT / 'runs' / name / entry['source']) == entry['source_sha256'], name + ': export changed')
    for lock in ('blind-lock', 'judgment-lock', 'codex-judgment-lock'):
        for path, sha in load('scoring/' + lock + '.json')['sha256'].items():
            check(digest(ROOT / 'scoring' / path) == sha, 'Changed evidence: ' + path)
    print('Verified 28 PCB and brief hashes, 8 source exports, common tscircuit prompt and blind/judge locks.')
    if not options.drc:
        return
    print('KiCad', subprocess.check_output(['kicad-cli','version'], text=True).strip())
    passed = []
    mismatches = []
    with concurrent.futures.ThreadPoolExecutor(options.jobs) as pool:
        for n, result in zip(manifest, pool.map(drc, manifest)):
            baseline = scores[n]['drc_baseline']
            expected = tuple(baseline[k] for k in ('unconnected', 'errors', 'parity'))
            ok = not any(result)
            if ok:
                passed.append(n)
            if ok != (not any(expected)):
                mismatches.append(n)
            print(n, 'PASS' if ok else 'FAIL', 'opens/errors/parity:', result,
                  '' if result == expected else 'frozen: ' + str(expected))
    print(f'{len(passed)}/{len(manifest)} passed; {sum(n in geometry for n in passed)}/{len(geometry)} tscircuit.')
    check(not mismatches, 'Pass/fail drift: ' + ', '.join(mismatches))


if __name__ == '__main__':
    main()
