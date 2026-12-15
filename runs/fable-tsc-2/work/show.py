"""usage: show.py <tag>  -> unconnected + error items of runs/<tag>/drc.json (positions relative to J20, y up)"""
import json, sys
d = json.load(open(f"runs/{sys.argv[1]}/drc.json"))
P = lambda i: (i["description"][:70], round(i["pos"]["x"] - 82.775, 2), round(26.775 - i["pos"]["y"], 2))
for v in d["unconnected_items"]: print(" UNC", [P(i) for i in v["items"]])
for v in d["violations"]:
    if v["severity"] == "error": print(" ERR", v["type"], v["description"][60:140], [P(i) for i in v["items"]])
