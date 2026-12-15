# Run gen.ts for config variants; print pack status, keep-in, overlaps, unplaced.
import json, subprocess, sys, copy
base = json.load(open(sys.argv[1]))
variants = json.loads(sys.argv[2])  # list of [name, patch-dict-of-python-code]
for name, code in variants:
    c = copy.deepcopy(base)
    exec(code, {'c': c})
    path = f'runs/{name}.json'
    json.dump(c, open(path, 'w'), indent=1)
    out = subprocess.run(['bun', 'gen.ts', path, f'runs/{name}.circuit.json'], capture_output=True, text=True, timeout=1200).stdout
    head = [l for l in out.splitlines() if l.startswith('{')]
    ki = subprocess.run(['python3', 'keepin.py', f'runs/{name}.circuit.json'], capture_output=True, text=True).stdout.strip().splitlines()
    up = subprocess.run(['python3', 'unplaced.py', f'runs/{name}.circuit.json'], capture_output=True, text=True).stdout.strip()
    print('==', name, head[0][:110] if head else out[-300:])
    print('  ', ki[-2][:150]); print('  ', ki[-1][:230]); print('  ', up)
