# result.py RUN "note" — collect the numbers of the delivered board into result.json (drc.json, logs/metrics.json, logs/import-final.json)
import json, sys, collections, time, os, glob
run = sys.argv[1]
drc = json.load(open("drc.json")); m = json.load(open("logs/metrics.json")); imp = json.loads(open("logs/import-final.json").read().strip().splitlines()[-1])
meta = json.load(open(f"work/{run}.meta.json"))
by = collections.Counter((v["severity"], v["type"]) for v in drc.get("violations", []))
res = {
    "contestant": "fable-tsc-1", "tool": "tscircuit 0.0.3350 (@tscircuit/core packer + capacity-autorouter), KiCad 10.0.5 for import/DRC/renders",
    "board": {"width_mm": 33, "height_mm": 31, "area_mm2": 1023, "layers": 6, "footprints": m["footprints"], "all_on_top": m["all_top"], "outside_keepin": m["outside_keepin"]},
    "completion": {"ratsnest_total": 315, "unconnected": len(drc.get("unconnected_items", [])), "tscircuit_unrouted_before_pours": json.load(open("logs/import-nz.json"))["unrouted"]},
    "drc": {"flags": "--severity-all --schematic-parity", "errors": sum(n for (s, _), n in by.items() if s == "error"), "warnings": sum(n for (s, _), n in by.items() if s == "warning"),
            "schematic_parity": len(drc.get("schematic_parity", [])), "by_type": {f"{s}:{t}": n for (s, t), n in sorted(by.items(), key=lambda kv: -kv[1])}},
    "routing": {"vias": m["vias"], "track_segments": m["segments"], "track_length_mm": m["track_length_mm"]},
    "rf": m["rf"], "decoupling_median_mm": m["decoupling_median_mm"], "decoupling_mm": m["decoupling_mm"],
    "frames": len(glob.glob("frames/[0-9]*.svg")), "frames_reconstructed": True,
    "wall_clock_min": round((time.time() - int(open(".start_epoch").read())) / 60, 1), "cost_usd": 0, "heypcb_spend_usd": 0,
    "tscircuit_run": {"name": run, "cfg": {k: v for k, v in meta["cfg"].items() if k != "order"}, "pack_order": meta["order"]},
    "note": sys.argv[2] if len(sys.argv) > 2 else "",
}
json.dump(res, open("result.json", "w"), indent=1)
print(json.dumps({k: res[k] for k in ("completion", "drc", "routing", "decoupling_median_mm", "frames", "wall_clock_min")}, indent=1))
print(json.dumps(res["rf"]))
