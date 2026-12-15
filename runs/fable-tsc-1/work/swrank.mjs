// swrank.mjs — rank sweep placements (sw/pm.jsonl + sw/index.json) by RF path, decoupling, crystal distance
import fs from "node:fs"
const D = process.argv[3] ?? "sw"
const idx = JSON.parse(fs.readFileSync(`${D}/index.json`, "utf8"))
const rows = fs.readFileSync(`${D}/pm.jsonl`, "utf8").trim().split("\n").map((l) => JSON.parse(l)).map((r) => {
  const k = r.run.replace(".json", "")
  const rf = r.rf["U3.35-J1.1"] + r.rf["U10.B9-J10.1"] + r.ble_path
  const xt = r.misc["U5.34-Y1.1"] + r.misc["U5.1-Y2.1"]
  const err = fs.readFileSync(k + ".log", "utf8").match(/error/g)?.length ?? 0
  return { k, ...idx[k], rf: +rf.toFixed(1), ble: r.ble_path, j1: r.rf["U3.35-J1.1"], j10: r.rf["U10.B9-J10.1"], dec: r.dec_median, decmax: r.dec_max, xt: +xt.toFixed(1), sw: r.misc["U1.5-L1.1"], hpwl: r.hpwl, out: r.outside.length, ko: r.keepouts, err,
    score: +(rf + 3 * r.dec_median + 0.5 * xt + 0.5 * r.misc["U1.5-L1.1"] + r.hpwl / 100).toFixed(1) }
}).sort((a, b) => a.score - b.score)
for (const r of rows.slice(0, +(process.argv[2] ?? 25))) console.log(JSON.stringify(r))
console.log("bad:", rows.filter((r) => r.out || r.ko !== "ok" || r.err).length, "of", rows.length)
