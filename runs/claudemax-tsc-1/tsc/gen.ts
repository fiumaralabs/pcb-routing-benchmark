// Build the C1 board as a tscircuit circuit from the extracted KiCad data,
// let tscircuit pack + autoroute it, and dump circuit JSON.
// Usage: bun gen.ts <config.json> <out.circuit.json>
import { Circuit } from "@tscircuit/core"
import React from "react"
import fs from "node:fs"

const h = React.createElement as any
const cfg = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
const outPath = process.argv[3]
const board: any[] = JSON.parse(fs.readFileSync(cfg.boardJson, "utf8"))

// KiCad is Y-down, tscircuit is Y-up: flip every y.
const isCu = (p: any) => p.layers.some((l: string) => l.endsWith(".Cu"))
const sanitize = (n: string) => "N_" + n.replace(/[^A-Za-z0-9]/g, "_")

// nets with >= 2 copper pads need routing
const netPads = new Map<string, number>()
for (const f of board) for (const p of f.pads.filter(isCu)) netPads.set(p.net, (netPads.get(p.net) ?? 0) + 1)
const routedNets = [...netPads].filter(([n, c]) => n && c >= 2).map(([n]) => n)
const netMap: Record<string, string> = {}
for (const n of routedNets) netMap[sanitize(n)] = n

const RF = new Set(cfg.rfNets ?? [])
const POWER = new Set(cfg.powerNets ?? [])

function rotPts(pts: number[][], deg: number) {
  const a = (deg * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a)
  // KiCad rotation (Y-down, angle CCW on screen) == rotate by -deg in Y-down math frame
  return pts.map(([x, y]) => [x * c + y * s, -x * s + y * c])
}

function padElements(f: any, mirrorX: boolean, origin: number[]) {
  const els: any[] = []
  const used = new Set<string>()
  const portOf: any[] = []
  const pinLabels: Record<string, string> = {}
  const [ox, oy] = origin
  f.pads.filter(isCu).forEach((p: any, i: number) => {
    // tscircuit ports must be pinN: keep the KiCad number when numeric and unique,
    // otherwise (BGA ball names, duplicate GND lands) use 1000+index and label it
    let port = /^\d+$/.test(p.number) && !used.has(p.number) ? `pin${p.number}` : `pin${1000 + i}`
    used.add(p.number)
    if (port !== `pin${p.number}`) pinLabels[port] = /^\d+$/.test(p.number) ? `P${p.number}_${i}` : p.number
    portOf.push({ port, number: p.number, net: p.net })
    const sx = mirrorX ? -1 : 1
    // absolute target (tscircuit frame) = (p.x, -p.y) + footprint origin shift; local = mirrored for bottom
    const x = sx * (p.x - ox), y = -p.y - oy
    const swap = Math.round(p.orient) % 180 === 90
    const w = swap ? p.h : p.w, ht = swap ? p.w : p.h
    const onBottom = p.layers.includes("B.Cu") && !p.layers.includes("F.Cu")
    const layer = mirrorX ? (onBottom ? "top" : "bottom") : onBottom ? "bottom" : "top"
    const common = { key: port, portHints: [port], pcbX: x, pcbY: y }
    if (p.drill > 0) {
      els.push(h("platedhole", { ...common, shape: "pill", outerWidth: w, outerHeight: ht, holeWidth: p.drill, holeHeight: p.drill_y || p.drill }))
    } else if (p.shape_id === 0) {
      els.push(h("smtpad", { ...common, layer, shape: "circle", radius: p.w / 2 }))
    } else if (p.shape_id === 6) {
      // custom pad: polygon primitive, rotated by pad orientation
      const pts = rotPts(p.primitive, p.orient).map(([px, py]) => ({ x: sx * (p.x + px - ox), y: -(p.y + py) - oy }))
      els.push(h("smtpad", { ...common, pcbX: undefined, pcbY: undefined, layer, shape: "polygon", points: pts }))
    } else {
      const r = p.shape_id === 4 ? p.rr * Math.min(p.w, p.h) : 0
      els.push(h("smtpad", { ...common, layer, shape: "rect", width: w, height: ht, ...(r > 0 ? { cornerRadius: r } : {}) }))
    }
  })
  return { els, portOf, pinLabels }
}

const children: any[] = []
const chipEls: Record<string, any> = {}
const portsByRef: Record<string, any[]> = {}
for (const f of board) {
  const isJ20 = f.ref === "J20"
  const mirror = isJ20 && cfg.j20Bottom
  const origin = isJ20 && cfg.j20Origin ? cfg.j20Origin : [0, 0]
  const { els, portOf, pinLabels } = padElements(f, mirror, origin)
  portsByRef[f.ref] = portOf
  const fpChildren = [...els]
  // footprint rule areas (U.FL body keepout) as rect keepouts, via scanline decomposition
  for (const k of cfg.keepouts ? f.keepouts ?? [] : []) {
    const ys = [...new Set(k.pts.map((p: number[]) => p[1]))].sort((a: any, b: any) => a - b) as number[]
    for (let i = 0; i + 1 < ys.length; i++) {
      const ym = (ys[i] + ys[i + 1]) / 2
      const xs: number[] = []
      k.pts.forEach((a: number[], j: number) => {
        const b = k.pts[(j + 1) % k.pts.length]
        if (a[0] === b[0] && Math.min(a[1], b[1]) < ym && ym < Math.max(a[1], b[1])) xs.push(a[0])
      })
      xs.sort((a, b) => a - b)
      // tscircuit rotates keepout centres but not their width/height, so tile each rect
      // with squares (90-degree invariant) of side = the shorter edge
      for (let j = 0; j + 1 < xs.length; j += 2) {
        const [x0, x1, y0, y1] = [xs[j], xs[j + 1], ys[i], ys[i + 1]]
        const a = Math.min(x1 - x0, y1 - y0), nx = Math.ceil((x1 - x0) / a - 1e-9), ny = Math.ceil((y1 - y0) / a - 1e-9)
        for (let u = 0; u < nx; u++) for (let v = 0; v < ny; v++) {
          const cx = nx === 1 ? (x0 + x1) / 2 : x0 + a / 2 + (u * (x1 - x0 - a)) / (nx - 1)
          const cy = ny === 1 ? (y0 + y1) / 2 : y0 + a / 2 + (v * (y1 - y0 - a)) / (ny - 1)
          fpChildren.push(h("keepout", { key: `ko${i}_${j}_${u}_${v}`, shape: "rect", pcbX: cx, pcbY: -cy, width: a, height: a, layers: ["top"] }))
        }
      }
    }
  }
  if (f.courtyard && !isJ20) {
    // ponytail: courtyard inset s + pack gap g = 0.5+s makes the one pack gap act as both
    // part-to-part spacing (g-2s) and the 0.5 mm castellation keep-in (g-s)
    const s = cfg.courtyardInset ?? 0
    let [l, t, r, b] = f.courtyard
    if (cfg.symmetricCourtyard) {
      // centre the courtyard on the copper-pad bbox (the packer's component centre) so an
      // offset courtyard can never be mis-rotated; grows only asymmetric parts (U.FL)
      const cu = f.pads.filter(isCu)
      const cx = (Math.min(...cu.map((p: any) => p.x - p.w / 2)) + Math.max(...cu.map((p: any) => p.x + p.w / 2))) / 2
      const cy = (Math.min(...cu.map((p: any) => p.y - p.h / 2)) + Math.max(...cu.map((p: any) => p.y + p.h / 2))) / 2
      const hx = Math.max(cx - l, r - cx), hy = Math.max(cy - t, b - cy)
      ;[l, t, r, b] = [cx - hx, cy - hy, cx + hx, cy + hy]
    }
    fpChildren.push(h("courtyardrect", { key: "crt", pcbX: (l + r) / 2, pcbY: -(t + b) / 2, width: r - l - 2 * s, height: b - t - 2 * s }))
  }
  // J20 is static: the packer treats its courtyard as one obstacle box, so give it a
  // token courtyard in a board corner; the keep-in comes from the pack bounds instead
  if (isJ20 && cfg.j20TinyCourtyard) fpChildren.push(h("courtyardrect", { key: "crt", pcbX: cfg.j20TinyCourtyard[0], pcbY: cfg.j20TinyCourtyard[1], width: 0.01, height: 0.01 }))
  const props: any = { key: f.ref, name: f.ref, footprint: h("footprint", {}, ...fpChildren) }
  if (Object.keys(pinLabels).length) props.pinLabels = pinLabels
  if (isJ20) {
    // J20 is the only pinned part; pads land on the 33x31 edge for any origin shift
    props.pcbX = origin[0]
    props.pcbY = origin[1]
    if (mirror) props.layer = "bottom"
  }
  if (cfg.margins?.[f.ref]) Object.assign(props, cfg.margins[f.ref])
  chipEls[f.ref] = h("chip", props)
}
// nested pack groups (cfg.innerGroups): listed members are packed together, in listed order
// members may name an earlier group, so groups nest (packer order is by pad count, not listing)
const grouped = new Set<string>()
for (const g of cfg.innerGroups ?? []) {
  chipEls[g.name] = h("group", { key: "g_" + g.name, name: g.name, ...g.props }, ...g.members.map((r: string) => chipEls[r]))
  g.members.forEach((r: string) => grouped.add(r))
}
for (const g of cfg.innerGroups ?? []) if (!grouped.has(g.name)) children.push(chipEls[g.name])
for (const r of cfg.order ?? board.map((f: any) => f.ref)) if (!grouped.has(r)) children.push(chipEls[r])

for (const n of routedNets) children.push(h("net", { key: "net_" + n, name: sanitize(n) }))
let ti = 0
for (const f of board) {
  for (const { port, net } of portsByRef[f.ref]) {
    if (!netMap[sanitize(net)]) continue
    const tp: any = { key: "t" + ti++, from: `.${f.ref} > .${port}`, to: `net.${sanitize(net)}` }
    if (RF.has(net)) { tp.thickness = cfg.rfWidth ?? 0.199; tp.maxViaCount = 0; if (cfg.rfPhase) tp.routingPhaseIndex = 0 }
    else if (POWER.has(net) && cfg.powerWidth) tp.thickness = cfg.powerWidth
    children.push(h("trace", tp))
  }
}

// RF first, on an empty board, with the RF50 clearance; everything else routes afterwards
if (cfg.rfPhase) children.push(h("autoroutingphase", { key: "ph_rf", name: "rf", phaseIndex: 0, ...cfg.rfPhase }))
for (const pour of cfg.pours ?? []) children.push(h("copperpour", { key: "pour_" + pour.layer, ...pour, connectsTo: `net.${sanitize(pour.net)}` }))

const bp: any = { ...cfg.boardProps }
const circuit = new Circuit()
circuit.schematicDisabled = true
const t0 = Date.now()
const events: any[] = []
for (const ev of cfg.logEvents ?? []) circuit.on(ev as any, (e: any) => events.push({ t: Date.now() - t0, ev, msg: e?.message ?? e?.error?.message, progress: e?.progress }))
if (cfg.dumpPackInput) circuit.on("debug:logOutput" as any, (e: any) => { if (String(e.name).startsWith("packInput-") && !String(e.name).includes("circuitjson")) fs.writeFileSync(cfg.dumpPackInput.replace(".json", "." + e.name + ".json"), JSON.stringify(e.content)) })
// cfg.groupProps: wrap every part in one subcircuit group whose width/height bound the pack
// (keep-in) without an outline clip; the board itself stays the real 33x31 rectangle
const inner = cfg.groupProps ? [h("group", { key: "som", name: "som", subcircuit: true, ...cfg.groupProps }, ...children)] : children
circuit.add(h("board", bp, ...inner))
await circuit.renderUntilSettled()
const cj = circuit.getCircuitJson()
fs.writeFileSync(outPath, JSON.stringify(cj))
fs.writeFileSync(outPath.replace(/\.json$/, ".netmap.json"), JSON.stringify({ netMap, portsByRef }))
const count = (t: string) => cj.filter((e: any) => e.type === t).length
const errs = cj.filter((e: any) => /error/.test(e.type))
console.log(JSON.stringify({
  secs: (Date.now() - t0) / 1000,
  components: count("pcb_component"), traces: count("pcb_trace"), vias: count("pcb_via"), pours: count("pcb_copper_pour"),
  errors: errs.length, errorTypes: [...new Set(errs.map((e: any) => e.type))],
}))
for (const e of errs.slice(0, 15)) console.log(" ", e.type, (e.message ?? "").slice(0, 300))
fs.writeFileSync(outPath.replace(/\.json$/, ".events.json"), JSON.stringify(events))
