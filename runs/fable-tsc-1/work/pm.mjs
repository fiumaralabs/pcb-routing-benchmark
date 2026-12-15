// pm.mjs — placement numbers straight from a circuit json (check only): bun pm.mjs run.json
import fs from "node:fs"
const cj = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
const B = JSON.parse(fs.readFileSync("board.json", "utf8"))
const by = {}
for (const e of cj) (by[e.type] ??= []).push(e)
const src = Object.fromEntries(by.source_component.map((e) => [e.source_component_id, e.name]))
const comp = Object.fromEntries(by.pcb_component.map((e) => [e.pcb_component_id, { ...e, name: src[e.source_component_id] }]))
const pos = {}
for (const e of [...by.pcb_smtpad, ...(by.pcb_plated_hole ?? [])]) {
  const name = comp[e.pcb_component_id].name.replace(/^J20[LBRT]$/, "J20")
  const x = e.x ?? (Math.min(...e.points.map((p) => p.x)) + Math.max(...e.points.map((p) => p.x))) / 2
  const y = e.y ?? (Math.min(...e.points.map((p) => p.y)) + Math.max(...e.points.map((p) => p.y))) / 2
  for (const hh of e.port_hints ?? []) if (e.type === "pcb_plated_hole" || name !== "J20") pos[`${name}.${hh}`] ??= { x, y }
}
const d = (a, b) => (pos[a] && pos[b] ? +Math.hypot(pos[a].x - pos[b].x, pos[a].y - pos[b].y).toFixed(2) : null)
const pairs = (l) => Object.fromEntries(l.map(([a, b]) => [`${a}-${b}`, d(a, b)]))
const DEC = { C31: "U5.10", C32: "U5.22", C33: "U5.36", C34: "U5.47", C30: "U5.48", C36: "U5.43", C37: "U5.33", C39: "U5.33", C35: "U5.45", C43: "U8.8",
  C80: "U10.B1", C81: "U10.J4", C4: "U3.42", C5: "U3.43", C6: "U3.42", C7: "U3.43", C1: "U3.43", C2: "U3.42", C3: "U3.43", C8: "U1.2", C9: "L1.2", C22: "U3.24", C26: "U3.14" }
const dec = Object.entries(DEC).map(([c, t]) => d(`${c}.1`, t)).sort((a, b) => a - b)
let hpwl = 0
const nets = {}
for (const f of B.footprints) for (const p of f.pads) if (p.net && p.net !== "GND" && pos[`${f.ref}.${p.num}`]) (nets[p.net] ??= []).push(pos[`${f.ref}.${p.num}`])
for (const ps of Object.values(nets)) if (ps.length > 1) hpwl += Math.max(...ps.map((p) => p.x)) - Math.min(...ps.map((p) => p.x)) + Math.max(...ps.map((p) => p.y)) - Math.min(...ps.map((p) => p.y))
// U.FL keepouts must have followed the part: GND pads inside, signal pad outside
let ko = "ok"
for (const k of by.pcb_keepout ?? []) k.r = [k.center.x - k.width / 2, k.center.y - k.height / 2, k.center.x + k.width / 2, k.center.y + k.height / 2]
const inside = (p, r) => p.x > r[0] + 1e-6 && p.x < r[2] - 1e-6 && p.y > r[1] + 1e-6 && p.y < r[3] - 1e-6
for (const j of ["J1", "J2", "J10"]) {
  const rs = (by.pcb_keepout ?? []).filter((k) => comp[k.pcb_component_id]?.name === j).map((k) => k.r)
  if (rs.length !== 3 || rs.some((r) => inside(pos[`${j}.1`], r)) || !rs.some((r) => inside(pos[`${j}.2`], r))) ko = "BAD " + j
}
const outside = Object.values(comp).filter((c) => !c.name.startsWith("J20") && (Math.abs(c.center.x) > 15 || Math.abs(c.center.y) > 14)).map((c) => c.name)
const ble = [["U5.31", "L4.1"], ["L4.2", "L5.1"], ["L5.2", "L6.1"], ["L6.2", "J2.1"]].reduce((s, [a, b]) => s + d(a, b), 0)
console.log(JSON.stringify({
  run: process.argv[2], hpwl: +hpwl.toFixed(1), dec_median: dec[dec.length >> 1], dec_max: dec[dec.length - 1], keepouts: ko, outside, ble_path: +ble.toFixed(2),
  rf: pairs([["U3.35", "J1.1"], ["U10.B9", "J10.1"], ["U5.31", "L4.1"], ["L4.2", "L5.1"], ["L4.2", "C40.1"], ["L5.2", "L6.1"], ["L5.2", "C41.1"], ["L6.2", "J2.1"], ["L6.2", "C42.1"]]),
  misc: pairs([["U1.5", "L1.1"], ["L1.2", "C9.1"], ["U1.2", "C8.1"], ["U5.34", "Y1.1"], ["U5.35", "Y1.3"], ["U5.1", "Y2.1"], ["U5.2", "Y2.2"]]),
  at: Object.fromEntries(Object.values(comp).filter((c) => /^(U\d+|J1|J2|J10|Y1|Q1|L1)$/.test(c.name)).map((c) => [c.name, [+c.center.x.toFixed(1), +c.center.y.toFixed(1), c.rotation ?? 0]])),
}))
