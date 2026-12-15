"""Per-stage settings search. The router is deterministic, so a stage that
succeeded once succeeds again with the same inputs. Each round keeps the
settings that got earlier stages through and tries K variants of per-stage
routing tolerances (<autoroutingphase> props) only on the first failing stage.
usage: propsearch.py BASE_CFG.json NAME [rounds]"""
import json, os, re, subprocess, sys, time

base = json.load(open(sys.argv[1])); name = sys.argv[2]
rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 10
start = int(sys.argv[4]) if len(sys.argv) > 4 else 0
n = len(base["netPhases"])
props = list(base.get("phaseProps", [])) + [None] * (n - len(base.get("phaseProps", [])))
VARS = [{"minTraceToPadEdgeClearance": 0.11}, {"minTraceToPadEdgeClearance": 0.12},
        {"minTraceToPadEdgeClearance": 0.105, "minViaEdgeToPadEdgeClearance": 0.12},
        {"minTraceWidth": 0.11}, {"minTraceToPadEdgeClearance": 0.13}, {"minViaEdgeToPadEdgeClearance": 0.15}]
os.makedirs(f"runs/{name}", exist_ok=True)
logf = open(f"runs/{name}/search.log", "a")


def say(*a):
    m = time.strftime("%H:%M:%S ") + " ".join(map(str, a)); print(m, flush=True); logf.write(m + "\n"); logf.flush()


def reach(tag):
    t = open(f"runs/{tag}.log").read()
    ends = {int(i) for i in re.findall(r"autorouting:end phase (\d+)", t)}
    k = 0
    while k in ends:
        k += 1
    return k  # number of stages completed in order


nxt = start
for rnd in range(rounds):
    procs = []
    for k, v in enumerate(VARS):
        p = list(props)
        p[nxt] = {**(props[nxt] or {}), **v}
        tag = f"{name}/r{rnd}v{k}"
        json.dump({**base, "phaseProps": p}, open(f"runs/{tag}.json", "w"))
        procs.append((tag, p, subprocess.Popen(f"timeout 1800 bun run c1.tsx runs/{tag}.json runs/{tag} > runs/{tag}.log 2>&1", shell=True)))
    say(f"round {rnd}: varying stage {nxt}")
    for _, _, pr in procs:
        pr.wait()
    best = max(procs, key=lambda x: reach(x[0]))
    r = reach(best[0])
    say("  reaches:", [(t.split('/')[-1], reach(t)) for t, _, _ in procs], "best", best[0], r)
    if r <= nxt:
        say("  no progress on stage", nxt); continue
    props = best[1]
    json.dump({"props": props, "best": best[0], "reach": r}, open(f"runs/{name}/state.json", "w"))
    if r >= n:
        say("  ALL STAGES ROUTED in", best[0]); break
    nxt = r
