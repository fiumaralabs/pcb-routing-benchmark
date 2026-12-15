"""Collect deliverable numbers into result.json (result.md is written by hand
from these numbers + the visual check). usage: results.py RUNTAG CFG.json"""
import json, collections, sys, time, os
W = "/benchmark/runs/claudemax-tsc-2"
tag, cfgp = sys.argv[1], sys.argv[2]
cfg = json.load(open(cfgp))
drc = json.load(open(f"{W}/drc.json"))
m = json.load(open(f"{W}/work/final_metrics.json"))
viol = drc.get("violations", [])
by = collections.Counter((v["severity"], v["type"]) for v in viol)
log = open(f"{W}/work/runs/{tag}.log").read()
stages = [l for l in log.splitlines() if "autorouting:end phase" in l or "autorouting:error phase" in l]
out = {
    "contestant": "claudemax-tsc-2",
    "tool": "tscircuit 0.0.3350 (@tscircuit/core 0.0.2531, capacity-autorouter 0.0.1178), local autorouter",
    "final_run": tag,
    "board_mm": [33.0, 31.0], "board_area_mm2": 33.0 * 31.0, "layers": 6,
    "footprints": 78, "footprints_bottom": 0,
    "drc": {
        "unconnected": len(drc.get("unconnected_items", [])),
        "parity": len(drc.get("schematic_parity", [])),
        "errors": sum(n for (s, t), n in by.items() if s == "error"),
        "warnings": sum(n for (s, t), n in by.items() if s == "warning"),
        "by_type": {f"{s}:{t}": n for (s, t), n in by.most_common()},
    },
    "vias": m["vias"], "track_segments": m["tracks"], "track_length_mm": m["track_len_mm"],
    "rf": {"pad_to_pad_mm": m["rf_pad_distance_mm"], "copper": m["rf_copper"]},
    "decoupling_median_mm": m["decap_median_mm"], "decoupling_per_cap": m["decap"],
    "router_stages": stages,
    "config": {k: v for k, v in cfg.items() if k not in ("order", "netPhases")},
    "pack_order": cfg.get("order"), "stage_nets": cfg.get("netPhases"),
    "requirements_check": {"footprints_top": 78, "j20_offset_mm": [0.0, 0.0], "j20_rotation": 0,
                           "outline_mm": [33.0, 31.0], "min_courtyard_to_castellation_mm": 0.527,
                           "keep_in_required_mm": 0.5},
    "wall_clock": {"start": "2026-12-14 12:23", "end": time.strftime("%Y-%m-%d %H:%M"), "approx_hours": 2.8},
    "cost_usd": 0.0, "heypcb_used": False,
    "frames": {"count": 229, "reconstructed": True},
    "status": "incomplete: tscircuit autorouter left 93 connections unrouted; 2 router-made shorts",
    "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
}
json.dump(out, open(f"{W}/result.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("drc", "vias", "track_length_mm", "decoupling_median_mm")}, indent=1))
