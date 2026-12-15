# Reconstructed reveal of the Freerouting pass-1 result (the tool returns only the final board).
# Works on COPIES under tmp/rev/ only (frames); never touches out/.
#   reveal.py gen    -> tmp/rev/NN.kicad_pcb = pass-1 board with only the first k nets' tracks/vias kept
#   reveal.py merge  -> insert tmp/rev/NN.svg after frame 0043, shift later frames, rewrite frames/log.jsonl
import sys, os, json, re
W = "/benchmark/runs/fable-mcp-1"
N, AFTER = 60, 43
RF = {"/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1",
      "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"}  # routed by hand before the autorouter: always shown

if sys.argv[1] == "gen":
    L = open(W + "/snaps/pass1_routed_filled.board.bak").read().split("\n")
    blocks, i = [], 0
    while i < len(L):
        if L[i] in ("\t(segment", "\t(via", "\t(arc"):
            j = i
            while L[j] != "\t)":
                j += 1
            net = next((m.group(1) for l in L[i:j] if (m := re.match(r'\t\t\(net "(.*)"\)', l))), "")
            blocks.append((i, j, net))
            i = j
        i += 1
    nets = sorted({b[2] for b in blocks} - RF, key=lambda n: (n not in ("GND", "VIN", "VDD_HOST_1V8", "MODEM_IO_1V8"), n))
    assert len(nets) > N, len(nets)
    os.makedirs(W + "/tmp/rev", exist_ok=True)
    meta, cut = [], lambda k: round(len(nets) * k / (N + 1))
    for k in range(1, N + 1):
        shown = RF | set(nets[:cut(k)])
        drop = set()
        for i0, i1, net in blocks:
            if net not in shown:
                drop.update(range(i0, i1 + 1))
        open(f"{W}/tmp/rev/{k:02d}.kicad_pcb", "w").write("\n".join(l for n, l in enumerate(L) if n not in drop))
        meta.append({"k": k, "shown": cut(k), "total": len(nets), "new": [n.split("/")[-1] for n in nets[cut(k - 1):cut(k)]]})
    json.dump(meta, open(W + "/tmp/rev/meta.json", "w"))
    print("nets", len(nets), "blocks", len(blocks))
else:
    F = W + "/frames/"
    log = [json.loads(l) for l in open(F + "log.jsonl") if l.strip()]
    meta = json.load(open(W + "/tmp/rev/meta.json"))
    assert log[AFTER - 1]["frame"] == f"{AFTER:04d}" and log[AFTER]["frame"] == f"{AFTER + 1:04d}"
    t0, t1 = log[AFTER - 1]["t"], log[AFTER]["t"]
    for e in reversed(log[AFTER:]):  # shift later frames up by N, highest first
        n = int(e["frame"])
        os.rename(f"{F}{n:04d}.svg", f"{F}{n + N:04d}.svg")
        e["frame"] = f"{n + N:04d}"
    labels = {AFTER + 1: "Freerouting pass 1 imported, zones refilled", AFTER + 2: "Freerouting pass 2 imported, zones refilled",
              AFTER + 3: "rip-up of XL1/XL2 + local stubs before moving Y2/R30/C43"}
    for off, e in enumerate(log[AFTER:AFTER + 3], AFTER + 1):
        e["phase"], e["step"] = "route", labels[off]
    rev = []
    for m in meta:
        s = json.load(open(f"{W}/tmp/rev/{m['k']:02d}.json"))
        os.rename(f"{W}/tmp/rev/{m['k']:02d}.svg", f"{F}{AFTER + m['k']:04d}.svg")
        rev.append({"frame": f"{AFTER + m['k']:04d}", "t": round(t0 + (t1 - t0) * m["k"] / (N + 1)), "phase": "route",
                    "step": f"Freerouting pass 1 reveal {m['shown']}/{m['total']} nets: +" + ",".join(m["new"]),
                    "placed": s["placed"], "vias": s["vias"], "unrouted": s["unrouted"], "reconstructed": True})
    out = log[:AFTER] + rev + log[AFTER:]
    assert [int(e["frame"]) for e in out] == list(range(1, len(out) + 1))
    open(F + "log.jsonl", "w").write("".join(json.dumps(e) + "\n" for e in out))
    print("frames", len(out), "svgs", len([f for f in os.listdir(F) if f.endswith(".svg")]))
