"""usage: mkresult.py <tag> '<json cfg of that run>'  -> ../result.json (numbers of the frozen deliverable)"""
import datetime, json, sys

tag, cfg = sys.argv[1], json.loads(sys.argv[2])
m = json.load(open(f"runs/{tag}/metrics.json"))
drc = json.load(open("../drc.json"))
log = [json.loads(l) for l in open("../frames/log.jsonl")]
start = datetime.datetime.fromisoformat(open("../START_TIME").read().strip())
now = datetime.datetime.now(start.tzinfo)
errs = {k.split(":")[1]: v for k, v in m["violations"].items() if k.startswith("error:")}
# the frozen drc.json must be the DRC of this very run
n_err = sum(v["severity"] == "error" for v in drc["violations"])
assert n_err == m["drc_errors"] and len(drc["unconnected_items"]) == m["unconnected"], (n_err, m["drc_errors"])
assert log[-1]["unrouted"] == m["unconnected"] and log[-1]["vias"] == m["vias"], log[-1]
res = {
    "contestant": "fable-tsc-2",
    "tool": "tscircuit 0.0.3350 (@tscircuit/core 0.0.2531 PackSolver2 packing, @tscircuit/capacity-autorouter 0.0.1178 'auto-local')",
    "final_run": tag,
    "final_run_config": cfg,
    "done_criteria_met": m["unconnected"] == 0 and m["drc_errors"] == 0 and m["parity"] == 0,
    "ratsnest_total": 315,
    "unconnected": m["unconnected"],
    "drc_errors": m["drc_errors"],
    "drc_errors_by_type": errs,
    "drc_warnings": m["drc_warnings"],
    "schematic_parity": m["parity"],
    "board_mm": m["board_mm"],
    "board_area_mm2": m["board_area_mm2"],
    "footprints": 78,
    "footprints_on_top": 78,
    "layers": 6,
    "vias": m["vias"],
    "track_length_mm": m["track_length_mm"],
    "track_segments": m["segments"],
    "gnd_zones": ["F.Cu", "In1.Cu"],
    "rf": m["rf"],
    "rf_total_length_mm": m["rf_total_length_mm"],
    "rf_total_vias": m["rf_total_vias"],
    "decoupling_median_mm": m["decoupling_median_mm"],
    "decoupling_max_mm": m["decoupling_max_mm"],
    "decoupling_mm": m["decoupling_mm"],
    "frames": len(log),
    "frames_reconstructed": True,
    "start": start.isoformat(),
    "end": now.isoformat(timespec="seconds"),
    "wall_clock_s": round((now - start).total_seconds()),
    "cost_usd": 0,
    "heypcb_usd": 0,
}
json.dump(res, open("../result.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("rf", "decoupling_mm", "final_run_config")}))
