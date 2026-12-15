# Drop frames numbered > N (and their log lines) so a phase can be regenerated.
import json, os, sys
N = int(sys.argv[1])   # -1 drops every frame
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frames")
L = [json.loads(l) for l in open(os.path.join(W, "log.jsonl"))]
for r in L:
    if r["frame"] > N and os.path.exists(os.path.join(W, "%04d.svg" % r["frame"])):
        os.remove(os.path.join(W, "%04d.svg" % r["frame"]))
open(os.path.join(W, "log.jsonl"), "w").write("".join(json.dumps(r) + "\n" for r in L if r["frame"] <= N))
print("kept", sum(1 for r in L if r["frame"] <= N))
