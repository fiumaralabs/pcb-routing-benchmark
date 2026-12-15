// gen.mjs — board.json (KiCad dump of the input board) -> tscircuit circuit -> pack (+ autoroute) -> circuit json
// usage: bun gen.mjs '{"gap":0.1,"route":true,"out":"run1","board":{...extra <board> props}}'
// Only J20 is pinned (pcbX/pcbY = board centre). Everything else is placed by tscircuit's packer, routed by its autorouter.
import { RootCircuit } from "@tscircuit/core"
import React from "react"
import fs from "node:fs"
const h = React.createElement
const cfg = { gap: 0.1, route: false, out: "run", board: {}, power: { VIN: 0.3, VDD_HOST_1V8: 0.25 }, direct: true, bind: true, gndTraces: true, phases: false,
  pours: ["top", "inner1", "bottom"], unbroken: true, order: null, ...JSON.parse(process.argv[2] ?? "{}") }
const B = JSON.parse(fs.readFileSync("board.json", "utf8"))
const FP = Object.fromEntries(B.footprints.map((f) => [f.ref, f]))
const hasCu = (p) => p.layers.some((l) => l.endsWith(".Cu"))
const tsNet = (n) => n.replace(/^\//, "").replace(/[^A-Za-z0-9]/g, "_")
// U.FL: the footprint carries an F.Cu rule area (no tracks / vias / pour) under the body; only the slot around pad 1 is open.
// Same area as three keepout rects (footprint coords, KiCad y down): [x0, y0, x1, y1]. Its two GND pads lie inside the
// area, so they get no trace: they join the F.Cu GND pour at the area boundary, as the footprint intends.
const UFL = ["J1", "J2", "J10"]
const UFL_KEEPOUT = [[-2, -1.1, -0.5, 2.05], [0.5, -1.1, 2, 2.05], [-0.5, -1.1, 0.5, 1.0]]

// one tscircuit pad element per KiCad copper pad (KiCad y is down, tscircuit y is up)
function padEl(p, hint, sx = 1) {
  const rot90 = Math.abs(p.rot % 180) === 90
  const [w, hh] = rot90 ? [p.h, p.w] : [p.w, p.h]
  const base = { pcbX: sx * p.x, pcbY: -p.y, portHints: [hint] }
  if (p.attr === 0) return h("platedhole", { ...base, shape: "pill", outerWidth: w, outerHeight: hh, holeWidth: p.drill, holeHeight: p.drill })
  if (p.shape === "0") return h("smtpad", { ...base, shape: "circle", radius: p.w / 2 })
  if (p.shape === "6") return h("smtpad", { shape: "polygon", points: p.poly.map(([x, y]) => ({ x: sx * x, y: -y })), portHints: [hint] })
  return h("smtpad", { ...base, shape: "rect", width: w, height: hh, ...(p.shape === "4" ? { cornerRadius: p.rr * Math.min(w, hh) } : {}) })
}

const sel = {} // "REF.padIndex" -> tscircuit port selector
const chips = {}
for (const f of B.footprints) {
  if (f.rot !== 0) throw new Error("parked footprint not at rot 0: " + f.ref)
  const pads = f.pads.map((p, i) => ({ ...p, i })).filter(hasCu)
  if (f.ref === "J20") {
    // J20 = castellation ring, pinned at the board centre. Modelled as four bottom-side strips (same pads, same
    // positions) because a single pinned part would be one packer obstacle covering the whole board.
    const strip = (p) => (p.attr !== 0 ? "J20R" : +p.num <= 14 ? "J20L" : +p.num <= 28 ? "J20B" : +p.num <= 42 ? "J20R" : "J20T")
    const m = 0.5 - cfg.gap + (cfg.keepin ?? 0) // pad inner edge + 0.5 mm = keep-in line; keepin = extra so courtyards stay inside too
    for (const s of ["J20L", "J20B", "J20R", "J20T"]) {
      const sp = pads.filter((p) => strip(p) === s)
      for (const p of sp) sel[`J20.${p.i}`] = `.${s} > .pin${p.num}`
      // bottom layer mirrors x, so pre-mirror the definition
      // packer margins turn the pad row into a full-length keep-out strip (ring + board corners)
      const mg = s === "J20L" || s === "J20R" ? { pcbMarginX: m, pcbMarginY: 7 } : { pcbMarginX: 10, pcbMarginY: m }
      chips[s] = h("chip", { name: s, layer: "bottom", pcbX: 0, pcbY: 0, ...mg, footprint: h("footprint", {}, ...sp.map((p) => padEl(p, p.num, -1))) })
    }
    continue
  }
  const seen = {}
  const els = pads.map((p) => {
    const k = (seen[p.num] = (seen[p.num] ?? 0) + 1)
    const hint = k > 1 || p.num === "" ? `dup${p.num}x${k}` : p.num
    sel[`${f.ref}.${p.i}`] = `.${f.ref} > .${/^\d+$/.test(hint) ? "pin" + hint : hint}`
    return padEl(p, hint)
  })
  const [l, t, r, b] = f.crtyd
  els.push(h("courtyardrect", { pcbX: (l + r) / 2, pcbY: -(t + b) / 2, width: r - l, height: b - t }))
  if (UFL.includes(f.ref)) for (const [x0, y0, x1, y1] of UFL_KEEPOUT) els.push(h("keepout", { shape: "rect", pcbX: (x0 + x1) / 2, pcbY: -(y0 + y1) / 2, width: x1 - x0, height: y1 - y0 }))
  chips[f.ref] = h("chip", { name: f.ref, footprint: h("footprint", {}, ...els) })
}

// nets + one trace per pad
const netPads = {}
const routed = (f, p) => hasCu(p) && p.net && !(UFL.includes(f.ref) && p.net === "GND")
for (const f of B.footprints) f.pads.forEach((p, i) => { if (routed(f, p)) (netPads[p.net] ??= []).push(`${f.ref}.${i}`) })
const cls = (n) => B.nets[n]?.class.split(",")[0] // "RF50,Default" -> RF50
const netEls = [], traceEls = [], names = {}
for (const [n, ps] of Object.entries(netPads)) {
  if (ps.length < 2) continue
  if (n === "GND" && !cfg.gndTraces) continue
  const name = tsNet(n)
  if (names[name]) throw new Error("net name clash " + n)
  names[name] = n
  const c = cls(n)
  netEls.push(h("net", { name, ...(c === "RF50" ? { nominalTraceWidth: 0.199, minTraceClearance: 0.15 } : c === "Power" ? { nominalTraceWidth: cfg.power[n] } : { nominalTraceWidth: 0.127 }),
    ...(n === "GND" ? { isGroundNet: true } : {}), ...(cfg.phases ? { routingPhaseIndex: c === "RF50" ? 0 : 1 } : {}) }))
  for (const k of ps) traceEls.push(h("trace", { from: sel[k], to: `net.${name}`, ...(c === "RF50" ? { thickness: 0.199 } : {}) }))
}
// decoupling: bind each cap to the power pin it serves (same information as chip decouplingFor); the packer then
// pulls the cap to that pin instead of to any pad of the rail
const DEC = { C31: "U5.10", C32: "U5.22", C33: "U5.36", C34: "U5.47", C30: "U5.48", C36: "U5.43", C37: "U5.33", C39: "U5.33", C35: "U5.45", C43: "U8.8",
  C80: "U10.B1", C81: "U10.J4", C4: "U3.42", C5: "U3.43", C6: "U3.42", C7: "U3.43", C1: "U3.43", C2: "U3.42", C3: "U3.43", C8: "U1.2", C9: "L1.2", C22: "U3.24", C26: "U3.14" }
// packer hints: explicit pad-to-pad traces between pads that are already on the same net. The packer pulls a pad that has
// such a partner to that partner only; without one, a GND / rail pad is pulled to every pad of the net (169 GND pads).
// The pads stay in their net, so the autorouter gets no extra connection from these.
const keyOf = (ref, num) => `${ref}.${FP[ref].pads.findIndex((p) => p.num === num && hasCu(p))}`
const padOf = (k) => FP[k.split(".")[0]].pads[+k.split(".")[1]]
const refOf = (k) => k.split(".")[0]
const bound = {}
const bind = (a, b) => {
  if (padOf(a).net !== padOf(b).net) throw new Error(`bind net mismatch ${a} ${b}`)
  ;(bound[a] ??= []).push(b); (bound[b] ??= []).push(a)
  traceEls.push(h("trace", { from: sel[a], to: sel[b] }))
}
if (cfg.direct) for (const [c, t] of Object.entries(DEC)) bind(keyOf(c, "1"), keyOf(...t.split(".")))
if (cfg.bind) {
  // every GND / big-rail pad of a small part -> the nearest pad of that net on the IC the part belongs to
  // (IC = first U* reached through the part's other pads; J20 only if no IC at that hop count)
  const isAnchor = (r) => /^U\d+$/.test(r) || r === "J20"
  const big = (n) => n === "GND" || netPads[n].length > 6
  const keysOf = (ref) => FP[ref].pads.map((p, i) => `${ref}.${i}`).filter((k) => routed(FP[ref], padOf(k)))
  const nbrs = (k) => bound[k] ?? (big(padOf(k).net) ? [] : netPads[padOf(k).net].filter((o) => o !== k))
  const anchorPad = (k0) => {
    const seen = new Set([refOf(k0)])
    let frontier = keysOf(refOf(k0)).filter((k) => k !== k0)
    for (let hop = 0; hop < 8 && frontier.length; hop++) {
      const entries = frontier.flatMap(nbrs).filter((e) => !seen.has(refOf(e)))
      const cands = entries.filter((e) => isAnchor(refOf(e))).flatMap((e) => keysOf(refOf(e))
        .filter((k) => padOf(k).net === padOf(k0).net && (refOf(k) !== "J20" || padOf(k).attr === 0))
        .map((k) => ({ k, j: refOf(k) === "J20" ? 1 : 0, d: Math.hypot(padOf(k).x - padOf(e).x, padOf(k).y - padOf(e).y) })))
      if (cands.length) return cands.sort((a, b) => a.j - b.j || a.d - b.d)[0].k
      for (const e of entries) seen.add(refOf(e))
      frontier = [...new Set(entries.map(refOf))].filter((r) => !isAnchor(r)).flatMap(keysOf)
    }
  }
  const log = []
  for (const f of B.footprints) {
    if (isAnchor(f.ref) || UFL.includes(f.ref)) continue
    for (const k of keysOf(f.ref)) if (big(padOf(k).net) && !bound[k]) {
      const a = anchorPad(k)
      if (a) bind(k, a)
      log.push(`${f.ref}.${padOf(k).num}>${a ? refOf(a) + "." + padOf(a).num : "-"}`)
    }
  }
  // 2.4 GHz chain: L6 / C42 follow the matching network (not the connector, which the packer places before them)
  bind(keyOf("L6", "2"), keyOf("C42", "1"))
  fs.writeFileSync(`${cfg.out}.binds.txt`, log.join(" ") + "\n")
}

// pack order: pad count first (tscircuit), JSX order breaks ties among the 2-pad parts
const ORDER = cfg.order ?? ("U3 U5 U10 U8 U1 Q1 Y1 J1 J10 J2 " +
  "C31 C32 C33 C34 C36 C37 C39 C35 C4 C5 C6 C7 C22 C1 C26 C81 C80 C43 C8 L1 C9 C30 C2 C3 Y2 L3 FB2 C44 C45 " +
  "L4 C40 L5 C41 L6 C42 R21 R22 R23 C23 C24 C25 R24 R25 R26 C27 C28 C29 R27 " +
  "R66 R67 R68 R69 R70 R71 R72 R73 R74 R75 R30 R31 R32 R33 R34 R80 R81 R90 R91").split(" ")
const refs = [...ORDER, ...Object.keys(chips).filter((r) => !ORDER.includes(r))]
if (new Set(refs).size !== Object.keys(chips).length) throw new Error("order list mismatch")

const c = new RootCircuit()
const t0 = Date.now()
c.schematicDisabled = true
let nPack = 0
c.on("solver:started", (d) => { if (d.solverName === "PackSolver2") fs.writeFileSync(`${cfg.out}.packinput${nPack++}.json`, JSON.stringify(d.solverParams)) })
fs.writeFileSync(`${cfg.out}.events.jsonl`, "")
const ev = { write: (l) => fs.appendFileSync(`${cfg.out}.events.jsonl`, l), end() {} }
c.on("board:renderPhaseStarted", (d) => fs.appendFileSync(`${cfg.out}.phases.log`, `${((Date.now() - t0) / 1000).toFixed(1)} ${d?.renderPhase ?? JSON.stringify(d).slice(0, 80)}\n`))
for (const e of ["packing:start", "packing:end", "packing:error", "autorouting:start", "autorouting:progress", "autorouting:end", "autorouting:error"])
  c.on(e, (d) => { const { debugGraphics, simpleRouteJson, ...rest } = d ?? {}; ev.write(JSON.stringify({ t: (Date.now() - t0) / 1000, e, ...rest }).slice(0, 2000) + "\n"); if (e !== "autorouting:progress") console.log(((Date.now() - t0) / 1000).toFixed(1), e, JSON.stringify(rest).slice(0, 300)) })
c.add(h("board", {
  width: 33, height: 31, // keep-in (pad inner edge + 0.5 mm) is enforced by the J20 strip margins above
  layers: 6, pcbPack: true, pcbPackGap: cfg.gap, placementDrcChecksDisabled: true,
  routingDisabled: !cfg.route, autorouter: "auto-local", minTraceWidth: 0.1, ...cfg.board,
}, ...refs.map((r) => chips[r]), ...netEls, ...traceEls,
  // GND pours: inner1 is a solid reference plane (reserved, the router drops GND vias onto it); top / bottom fill what is left
  ...cfg.pours.map((layer) => h("copperpour", { layer, connectsTo: "net.GND", ...(layer.startsWith("inner") && cfg.unbroken ? { unbroken: true } : {}) }))))
await c.renderUntilSettled()
const cj = c.getCircuitJson()
fs.writeFileSync(`${cfg.out}.json`, JSON.stringify(cj))
fs.writeFileSync(`${cfg.out}.meta.json`, JSON.stringify({ cfg, names, sel, order: refs }))
const types = {}
for (const e of cj) types[e.type] = (types[e.type] ?? 0) + 1
console.log(((Date.now() - t0) / 1000).toFixed(1), "s", JSON.stringify(types))
const errs = {}
for (const e of cj) if (e.type.includes("error")) (errs[e.type] ??= []).push(e.message)
for (const [k, v] of Object.entries(errs)) console.log(k, v.length, v.slice(0, 4).map((m) => String(m).slice(0, 260)))
ev.end()
