// Builds the tscircuit circuit for SOM-C1 from board.json (dump of the input KiCad board) and runs
// tscircuit's packer + autorouter. No part other than J20 gets coordinates; no copper is hand-drawn.
// usage: CFG='{"tag":"a","gap":0.2,"noroute":true}' bun run gen.jsx
import React from "react"
import fs from "fs"
import { RootCircuit } from "@tscircuit/core"

const h = React.createElement
const cfg = { tag: "t", gap: 0.2, noroute: false, mirrorBottom: true, ...JSON.parse(process.env.CFG ?? "{}") }
const board = JSON.parse(fs.readFileSync(new URL("./board.json", import.meta.url)))
const byRef = Object.fromEntries(board.map((f) => [f.ref, f]))
const outDir = new URL(`./runs/${cfg.tag}/`, import.meta.url).pathname
// reuse the pack order of an earlier run (its order.json), so a routed run repeats a swept placement
if (cfg.orderFrom) cfg.order = JSON.parse(fs.readFileSync(new URL(`./runs/${cfg.orderFrom}/order.json`, import.meta.url)))
fs.mkdirSync(outDir, { recursive: true })

// ---- footprints: exact pad geometry, KiCad y-down -> tscircuit y-up -------------------------------
const copperPads = (f) => f.pads.filter((p) => p.layers.length) // paste-only apertures are not copper
function withPorts(f) {
  // numeric, unique pad numbers keep their number (pinN); alphanumeric (U10 "A1") or repeated numbers
  // (U.FL "2" x2) get the next free pin number so every physical pad is its own port.
  const seen = new Set()
  let extra = Math.max(0, ...copperPads(f).map((p) => (/^\d+$/.test(p.num) ? +p.num : 0)))
  return copperPads(f).map((p) => {
    const ok = /^\d+$/.test(p.num) && !seen.has(p.num)
    seen.add(p.num)
    return { ...p, port: ok ? `pin${p.num}` : `pin${++extra}` }
  })
}
function padEl(p, key, ox = 0, oy = 0, sx = 1) {
  const quarter = Math.round(p.rot / 90) % 2 !== 0 // all footprints are at rot 0 in the input board
  const [w, hgt] = quarter ? [p.h, p.w] : [p.w, p.h]
  const at = { key, pcbX: sx * (p.x - ox), pcbY: -(p.y - oy), portHints: [p.port] }
  if (p.attr === "pth")
    return h("platedhole", { ...at, shape: "pill", outerWidth: w, outerHeight: hgt, holeWidth: p.drill[0], holeHeight: p.drill[1] })
  if (p.shape === "circle") return h("smtpad", { ...at, shape: "circle", radius: p.w / 2 })
  if (p.shape === "custom") {
    // ponytail: L1's custom pads modelled as their bounding rectangle (same extent); polygon if it ever matters
    const [l, t, r, b] = p.bbox
    return h("smtpad", { ...at, shape: "rect", pcbX: (l + r) / 2, pcbY: -(t + b) / 2, width: r - l, height: b - t })
  }
  return h("smtpad", { ...at, shape: "rect", width: w, height: hgt, ...(p.shape === "roundrect" ? { cornerRadius: p.rr * Math.min(w, hgt) } : {}) })
}
// U.FL footprint rule area (F.Cu: no tracks, no vias, no fill; pads allowed): x[-2,2] y[-1.1,2.05] minus the
// notch that is exactly signal pad 1 (work/keepouts.json). As [cx, cy (KiCad y-down), side] squares: the packer
// moves keepouts with the part but does not swap width/height on 90 deg rotations, so only squares stay exact.
const UFL = new Set(["J1", "J2", "J10"])
// cfg.uflWide: the squares also cover the courtyard strip outside the two GND pads (x to +-2.29, y to -1.4), so no track
// can fence a GND pad off from the F.Cu GND pour that has to connect it.
const UFL_KO = cfg.uflWide
  ? [[-1.09, -0.2, 2.4], [1.09, -0.2, 2.4], [-1.765, 1.525, 1.05], [-1.025, 1.525, 1.05], [1.025, 1.525, 1.05], [1.765, 1.525, 1.05]]
  : [[-0.95, -0.05, 2.1], [0.95, -0.05, 2.1], [-1.475, 1.525, 1.05], [-1.025, 1.525, 1.05], [1.025, 1.525, 1.05], [1.475, 1.525, 1.05]]
const pourLayers = new Set((cfg.pours ?? []).map((p) => p.layer))
const pinmap = {} // "CHIP.pinN" -> {ref, num}  (for the KiCad importer / verification)
const portOf = {} // "REF.<index of copper pad>" -> ".CHIP > .pinN"
const chips = []
for (const f of board) {
  if (f.ref === "J20") continue
  const pads = withPorts(f)
  pads.forEach((p, i) => {
    pinmap[`${f.ref}.${p.port}`] = { ref: f.ref, num: p.num }
    portOf[`${f.ref}.${i}`] = `.${f.ref} > .${p.port}`
  })
  const [l, t, r, b] = f.courtyard
  chips.push(
    h("chip", {
      key: f.ref, name: f.ref, doNotPlace: false,
      footprint: h("footprint", {},
        ...pads.map((p, i) => padEl(p, i)),
        ...(UFL.has(f.ref) && cfg.ufl !== false ? UFL_KO.map(([x, y, w], i) => h("keepout", { key: `ko${i}`, shape: "rect", pcbX: x, pcbY: -y, width: w, height: w, layers: cfg.uflAll === true || cfg.uflAll?.includes?.(f.ref) ? ["top", "inner1", "inner2", "inner3", "inner4", "bottom"] : ["top"] })) : []),
        h("courtyardrect", { key: "cy", pcbX: (l + r) / 2, pcbY: -(t + b) / 2, width: r - l, height: b - t })),
    }))
}
// J20 (the only pinned part): modelled as its four edge rows + the six bottom GND lands, each pinned at the
// exact position the single KiCad footprint puts them. Rows are declared on the bottom layer so the packer
// treats their pads as fixed network anchors instead of one board-sized obstacle.
const j20 = byRef.J20
const j20pads = copperPads(j20).map((p, i) => ({ ...p, idx: i }))
const rows = { L: [1, 14], B: [15, 28], R: [29, 42], T: [43, 56] }
const sx = cfg.mirrorBottom ? -1 : 1
const j20chips = []
for (const [side, [a, z]] of Object.entries(rows)) {
  const pads = j20pads.filter((p) => p.attr === "pth" && +p.num >= a && +p.num <= z).map((p) => ({ ...p, port: `pin${p.num}` }))
  const ox = (Math.min(...pads.map((p) => p.x)) + Math.max(...pads.map((p) => p.x))) / 2
  const oy = (Math.min(...pads.map((p) => p.y)) + Math.max(...pads.map((p) => p.y))) / 2
  pads.forEach((p) => {
    pinmap[`J20${side}.${p.port}`] = { ref: "J20", num: p.num }
    portOf[`J20.${p.idx}`] = `.J20${side} > .${p.port}`
  })
  // keep-in: pad obstacle inflated so that (margin + pack gap) = 0.5 mm from the pad inner edge
  const m = cfg.padMargin ?? 0.51 - cfg.gap
  j20chips.push(h("chip", { key: side, name: `J20${side}`, layer: "bottom", pcbX: ox, pcbY: -oy,
    pcbMarginLeft: m, pcbMarginRight: m, pcbMarginTop: m, pcbMarginBottom: m,
    footprint: h("footprint", {}, ...pads.map((p, i) => padEl(p, i, ox, oy, sx))) }))
}
const lands = j20pads.filter((p) => p.attr === "smd").map((p, i) => ({ ...p, port: `pin${i + 1}` }))
lands.forEach((p) => {
  pinmap[`J20G.${p.port}`] = { ref: "J20", num: p.num }
  portOf[`J20.${p.idx}`] = `.J20G > .${p.port}`
})
const landsChip = h("chip", { key: "G", name: "J20G", layer: "bottom", pcbX: 0, pcbY: 0,
  footprint: h("footprint", {}, ...lands.map((p, i) => padEl(p, i, 0, 0, sx))) })

// Rule areas in the 0.27 mm gaps between neighbouring castellations (all layers, outer 0.7 mm): the pad centres lie on
// the board edge, so a straight pad-to-pad link of two same-net neighbours would run on the routed edge itself.
const edgeKo = []
if (cfg.edgeKo) for (const [a, z] of Object.values(rows)) for (let n = a; n < z; n++) {
  const p = j20pads.find((q) => q.attr === "pth" && +q.num === n), q = j20pads.find((q) => q.attr === "pth" && +q.num === n + 1)
  const vertical = Math.abs(p.x - q.x) < 1e-6 // left/right rows: pads stacked in y
  const mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2, d = 0.25 // 0.35 mm inside the edge = centre of a strip from 0.1 outside to 0.6 inside
  edgeKo.push(h("keepout", { key: `ek${n}`, shape: "rect", layers: ["top", "inner1", "inner2", "inner3", "inner4", "bottom"],
    pcbX: vertical ? mx - Math.sign(mx) * d : mx, pcbY: vertical ? -my : -(my - Math.sign(my) * d), width: vertical ? 0.7 : 0.25, height: vertical ? 0.25 : 0.7 }))
}

// ---- netlist ---------------------------------------------------------------------------------------
const nets = {}
for (const f of board) copperPads(f).forEach((p, i) => {
  if (p.net && !p.net.startsWith("unconnected-")) (nets[p.net] ??= []).push({ ref: f.ref, num: p.num, sel: portOf[`${f.ref}.${i}`] })
})
const RF = new Set(["/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1", "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"])
// decoupling / bulk cap -> the IC supply pin it serves (from the schematic sheets); becomes a direct
// pin-to-pin trace, which the packer treats as a strong pull so the cap lands next to that pin.
const DECOUPLE = {
  C1: "U3.42", C2: "U3.43", C3: "U3.42", C4: "U3.43", C5: "U3.42", C6: "U3.43", C7: "U3.42", C8: "U1.2", C9: "L1.2",
  C30: "U5.48", C31: "U5.10", C32: "U5.22", C33: "U5.36", C34: "U5.47", C43: "U8.8", C80: "U10.B1", C81: "U10.J4",
  C36: "U5.33", C37: "U5.43", C39: "U5.33", C35: "U5.45", L1: "U1.6",
}
const netName = {} // KiCad net -> tscircuit net name
const sel = (refnum) => { const [ref, num] = refnum.split("."); const f = byRef[ref]; return portOf[`${ref}.${copperPads(f).findIndex((p) => p.num === num)}`] }
const traces = []
let tn = 0
const T = (from, to, extra = {}) => traces.push(h("trace", { key: `t${tn}`, name: `T${tn++}`, from, to, ...extra }))
for (const [net, pads] of Object.entries(nets)) {
  if (pads.length < 2) continue
  const rf = RF.has(net) ? { thickness: cfg.rfWidth ?? 0.199, ...(cfg.rfNoVia === false ? {} : { maxViaCount: 0 }), ...(cfg.rfPhase ? { routingPhaseIndex: 0 } : {}) } : {}
  const name = (netName[net] = net.replace(/^\//, "").replace(/[^A-Za-z0-9]+/g, "_"))
  if (pads.length === 2) { T(pads[0].sel, pads[1].sel, rf); continue }
  if (RF.has(net)) {
    // series element -> series element first, shunt part hangs off the first pad
    const series = pads.filter((p) => !p.ref.startsWith("C")), shunt = pads.filter((p) => p.ref.startsWith("C"))
    for (let i = 1; i < series.length; i++) T(series[i - 1].sel, series[i].sel, rf)
    for (const s of shunt) T(s.sel, series[0].sel, rf)
    continue
  }
  for (const p of pads) {
    // U.FL GND pads lie inside the footprint's own no-track area: only the top GND pour can reach them.
    if (net === "GND" && UFL.has(p.ref) && cfg.ufl !== false && pourLayers.has("top")) continue
    // castellated (plated, all-layer) GND pads sit directly in the GND plane
    if (net === "GND" && p.ref === "J20" && cfg.j20gnd === false && !p.sel.startsWith(".J20G")) continue
    const target = net !== "GND" && cfg.strong !== false ? DECOUPLE[p.ref] : undefined
    if (target && pads.some((q) => `${q.ref}.${q.num}` === target)) T(p.sel, sel(target))
    else T(p.sel, `net.${name}`)
  }
}
fs.writeFileSync(outDir + "pinmap.json", JSON.stringify({ pinmap, netName, decouple: DECOUPLE, rf: [...RF] }, null, 1))

// ---- board -------------------------------------------------------------------------------------------
const circuit = new RootCircuit()
let packN = 0
const t0 = Date.now()
circuit.add(
  h("board", {
    width: "33mm", height: "31mm", layers: 6, routingDisabled: !!cfg.noroute, schematicDisabled: true,
    placementDrcChecksDisabled: true, drcChecksDisabled: cfg.drc !== true,
    minTraceWidth: 0.1, minViaHoleDiameter: 0.15, minViaPadDiameter: 0.3, minBoardEdgeClearance: 0.25,
    ...(cfg.board ?? {}),
    ...(cfg.autorouter ? { autorouter: cfg.autorouter } : {}),
  },
    h("group", { name: "parts", pcbX: 0, pcbY: 0, width: "30mm", height: "28mm", pcbPackGap: `${cfg.gap}mm`, ...(cfg.pack ?? {}) },
      ...j20chips, ...chips),
    landsChip,
    ...edgeKo,
    ...(cfg.pours ?? []).map((p, i) => h("copperpour", { key: `pour${i}`, connectsTo: "net.GND", ...p })),
    ...(cfg.phases ?? []).map((p, i) => h("autoroutingphase", { key: `phase${i}`, ...p })),
    ...traces,
  ))
circuit.on("solver:started", (e) => {
  if (e.solverName !== "PackSolver2") return
  if (cfg.order) {
    // netlist-driven pack order: handed to the packer through its own `packFirst` input (core does not expose it as a prop)
    const name = Object.fromEntries(circuit.db.source_component.list().map((c) => [c.source_component_id, c.name]))
    const id = Object.fromEntries(circuit.db.pcb_component.list().map((c) => [name[c.source_component_id], c.pcb_component_id]))
    e.solverParams.packFirst = cfg.order.map((r) => id[r]).filter(Boolean)
  }
  if (cfg.strategy) e.solverParams.packPlacementStrategy = cfg.strategy
  fs.writeFileSync(outDir + `packinput${packN++}.json`, JSON.stringify(e.solverParams))
})
circuit.on("autorouting:progress", (e) => { if (cfg.progress) console.error("progress", JSON.stringify(e).slice(0, 200)) })
await circuit.renderUntilSettled()
const cj = circuit.getCircuitJson()
fs.writeFileSync(outDir + "circuit.json", JSON.stringify(cj))
// pack order (largest pad count first, stable) of the packed parts, for the reconstructed placement reveal
const scName = Object.fromEntries(cj.filter((e) => e.type === "source_component").map((e) => [e.source_component_id, e.name]))
const pcName = Object.fromEntries(cj.filter((e) => e.type === "pcb_component").map((e) => [e.pcb_component_id, scName[e.source_component_id]]))
const pin0 = JSON.parse(fs.readFileSync(outDir + "packinput0.json"))
const first = pin0.packFirst ?? [], rank = (c) => (first.indexOf(c.componentId) + 1 || 1e9)
fs.writeFileSync(outDir + "order.json", JSON.stringify(pin0.components.filter((c) => !c.isStatic).map((c, i) => [c, i])
  .sort(([a, i], [b, j]) => rank(a) - rank(b) || b.pads.length - a.pads.length || i - j).map(([c]) => pcName[c.componentId])))
// check: every U.FL keepout rectangle moved/rotated with its connector (signal pad outside, both GND pads inside)
for (const pc of cj.filter((e) => e.type === "pcb_component" && UFL.has(scName[e.source_component_id]))) {
  const kos = cj.filter((e) => e.type === "pcb_keepout" && e.pcb_component_id === pc.pcb_component_id)
  if (!kos.length) continue
  const inside = (p) => kos.some((k) => Math.abs(p.x - k.center.x) < k.width / 2 - 1e-3 && Math.abs(p.y - k.center.y) < k.height / 2 - 1e-3)
  const pads = cj.filter((e) => e.type === "pcb_smtpad" && e.pcb_component_id === pc.pcb_component_id)
  const n = pads.filter(inside).length
  if (n !== 2 || kos.length !== UFL_KO.length) console.log("UFL KEEPOUT MISPLACED", scName[pc.source_component_id], "pads inside", n, "rot", pc.rotation, JSON.stringify(kos.map((k) => [k.center, k.width, k.height])))
}

// ---- summary -----------------------------------------------------------------------------------------
const types = {}
for (const e of cj) types[e.type] = (types[e.type] ?? 0) + 1
const keep = (k) => /^pcb_|source_trace$|source_net$/.test(k)
console.log("elapsed_s", ((Date.now() - t0) / 1000).toFixed(1), JSON.stringify(Object.fromEntries(Object.entries(types).filter(([k]) => keep(k)))))
const errs = {}
for (const e of cj) if (/error/.test(e.type)) { const k = e.type + " " + (e.message ?? "").replace(/[\d.]+mm/g, "Nmm").slice(0, 260); errs[k] = (errs[k] ?? 0) + 1 }
for (const [k, n] of Object.entries(errs)) console.log(n, k)
const cy = cj.filter((e) => e.type === "pcb_courtyard_rect").map((c) => {
  const q = Math.round((c.ccw_rotation ?? 0) / 90) % 2 !== 0, w = q ? c.height : c.width, hh = q ? c.width : c.height
  return { id: c.pcb_component_id, x0: c.center.x - w / 2, x1: c.center.x + w / 2, y0: c.center.y - hh / 2, y1: c.center.y + hh / 2 }
})
let overlaps = 0, outside = 0
for (let i = 0; i < cy.length; i++) {
  const a = cy[i]
  if (a.x0 < -15 - 1e-6 || a.x1 > 15 + 1e-6 || a.y0 < -14 - 1e-6 || a.y1 > 14 + 1e-6) outside++
  for (let j = i + 1; j < cy.length; j++) { const b = cy[j]; if (a.x0 < b.x1 - 1e-6 && b.x0 < a.x1 - 1e-6 && a.y0 < b.y1 - 1e-6 && b.y0 < a.y1 - 1e-6) overlaps++ }
}
console.log("courtyards", cy.length, "overlaps", overlaps, "outside_keepin", outside)
