"""One-line KiCad DRC summary of runs/<tag>/drc.json + metrics.json."""
import json, collections, sys
for tag in sys.argv[1:]:
    d = json.load(open(f"runs/{tag}/drc.json")); m = json.load(open(f"runs/{tag}/metrics.json"))
    c = collections.Counter(v["type"] for v in d["violations"] if v["severity"] == "error")
    print(tag, "ERR", sum(c.values()), dict(c), "unc", len(d["unconnected_items"]), "par", len(d.get("schematic_parity", [])), "vias", m["vias"], "len", m["track_length_mm"],
          "rf", m["rf_total_length_mm"], m["rf_total_vias"], "dec", m["decoupling_median_mm"], m["decoupling_max_mm"])
