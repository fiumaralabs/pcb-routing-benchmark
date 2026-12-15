"""Staged tscircuit autorouting with retries.

Every round runs the full circuit (same deterministic pack) with the stages
already finished replayed from their saved pcbTracePaths; the first unfinished
stage is attempted by several router variants in parallel. The variant that
gets furthest donates its newly finished stages. All routing is tscircuit's.
usage: staged.py BASE_CFG.json NAME [max_rounds]"""
import json, os, subprocess, sys, time

base = json.load(open(sys.argv[1]))
name = sys.argv[2]
max_rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 8
os.makedirs(f"runs/{name}", exist_ok=True)
n_phases = len(base["netPhases"])
saved = {}  # phase index -> saved paths file
VARIANTS = json.loads(os.environ.get("VARIANTS", '[{"powerWidth": 0.25}, {"powerWidth": 0.2}, {"powerWidth": 0.15}, {"powerWidth": 0.2, "effort": "2x"}]'))
log = open(f"runs/{name}/staged.log", "a")


def say(*a):
    msg = time.strftime("%H:%M:%S ") + " ".join(map(str, a))
    print(msg, flush=True)
    log.write(msg + "\n"); log.flush()


for rnd in range(max_rounds):
    nxt = min(set(range(n_phases)) - set(saved), default=None)
    if nxt is None:
        break
    procs = []
    for k, var in enumerate(VARIANTS):
        tag = f"{name}/r{rnd}v{k}"
        cfg = {**base, **var, "savedPaths": {str(i): f for i, f in saved.items()}}
        json.dump(cfg, open(f"runs/{tag}.json", "w"))
        procs.append((tag, subprocess.Popen(f"timeout 1500 bun run c1.tsx runs/{tag}.json runs/{tag} > runs/{tag}.log 2>&1", shell=True)))
    say(f"round {rnd}: stage {nxt} ({len(base['netPhases'][nxt])} net patterns), {len(procs)} variants")
    for tag, p in procs:
        p.wait()
    best = None
    for tag, _ in procs:
        txt = open(f"runs/{tag}.log").read()
        # the last stage (GND -> plane vias) cannot be saved as paths; it only has to finish
        done = [i for i in range(n_phases) if os.path.exists(f"runs/{tag}/phase_{i}_paths.json")
                or (i == n_phases - 1 and f"autorouting:end phase {i} " in txt)]
        new = [i for i in done if i not in saved]
        say(f"  {tag}: stages with paths {done}")
        # stages complete in order; count how far past the saved prefix this variant got
        reach = 0
        while (nxt + reach) in done:
            reach += 1
        if best is None or reach > best[1]:
            best = (tag, reach)
    tag, reach = best
    if reach == 0:
        say(f"  no variant finished stage {nxt}; stopping")
        break
    for i in range(nxt, nxt + reach):
        saved[i] = f"runs/{tag}/phase_{i}_paths.json"
    say(f"  took stages {list(range(nxt, nxt + reach))} from {tag}")
    json.dump({"saved": saved, "last": tag}, open(f"runs/{name}/state.json", "w"))

say("final saved stages:", sorted(saved))
