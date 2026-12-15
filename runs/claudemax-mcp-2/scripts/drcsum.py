# summarize a kicad-cli DRC json
import json, sys, collections, re
d = json.load(open(sys.argv[1]))
print("violations:", dict(collections.Counter((v["severity"], v["type"]) for v in d["violations"])))
print("unconnected:", len(d["unconnected_items"]), " parity:", len(d.get("schematic_parity", [])))
un = collections.Counter()
for u in d["unconnected_items"]:
    nets = set()
    for it in u["items"]:
        m = re.search(r"\[([^\]]*)\]", it["description"]); nets.add(m.group(1) if m else "?")
    un[" / ".join(sorted(nets))] += 1
for k, v in un.most_common(60): print("  %3d %s" % (v, k))
if len(sys.argv) > 2:
    for v in d["violations"]:
        if v["severity"] == "error": print("ERR", v["type"], v["description"][:80], "|", " || ".join(i["description"][:70] for i in v["items"]), [ (round(i["pos"]["x"],2), round(i["pos"]["y"],2)) for i in v["items"]][:2])
