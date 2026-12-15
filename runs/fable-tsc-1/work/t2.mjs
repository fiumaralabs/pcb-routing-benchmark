// probe: (a) direct trace without routingPhaseIndex + routeRemaining=false is not routed, (b) two phases route,
// (c) <pcbkeepout> inside a footprint follows the packed position/rotation, (d) copperpour output
import { RootCircuit } from "@tscircuit/core"
import React from "react"
const h = React.createElement
const c = new RootCircuit()
c.schematicDisabled = true
const two = () => h("footprint", {},
  h("smtpad", { shape: "rect", width: 0.5, height: 0.5, pcbX: -0.5, pcbY: 0, portHints: ["1"] }),
  h("smtpad", { shape: "rect", width: 0.5, height: 0.5, pcbX: 0.5, pcbY: 0, portHints: ["2"] }),
  h("courtyardrect", { pcbX: 0, pcbY: 0, width: 1.8, height: 0.9 }))
const ufl = h("footprint", {},
  h("smtpad", { shape: "rect", width: 1.0, height: 1.05, pcbX: 0, pcbY: -1.525, portHints: ["1"] }),
  h("smtpad", { shape: "rect", width: 1.05, height: 2.2, pcbX: -1.475, pcbY: 0, portHints: ["2"] }),
  h("smtpad", { shape: "rect", width: 1.05, height: 2.2, pcbX: 1.475, pcbY: 0, portHints: ["dup2x2"] }),
  h("keepout", { shape: "rect", pcbX: -1.25, pcbY: -0.475, width: 1.5, height: 3.15 }),
  h("keepout", { shape: "rect", pcbX: 1.25, pcbY: -0.475, width: 1.5, height: 3.15 }),
  h("keepout", { shape: "rect", pcbX: 0, pcbY: 0.05, width: 1.0, height: 2.1 }),
  h("courtyardrect", { pcbX: 0, pcbY: -0.225, width: 4.59, height: 4.24 }))
c.add(h("board", { width: 16, height: 12, layers: 6, pcbPack: true, pcbPackGap: 0.3, placementDrcChecksDisabled: true, routeRemaining: false, autorouter: "auto-local",
    minViaHoleDiameter: 0.15, minViaPadDiameter: 0.3, minTraceToPadEdgeClearance: 0.16 },
  h("chip", { name: "R1", footprint: two() }), h("chip", { name: "R2", footprint: two() }), h("chip", { name: "R3", footprint: two() }),
  h("chip", { name: "J1", footprint: ufl }),
  h("net", { name: "GND", routingPhaseIndex: 1 }), h("net", { name: "RF", routingPhaseIndex: 0, nominalTraceWidth: 0.199 }), h("net", { name: "A", routingPhaseIndex: 1 }),
  h("trace", { from: ".R1 > .pin2", to: "net.GND" }), h("trace", { from: ".R2 > .pin2", to: "net.GND" }), h("trace", { from: ".R3 > .pin2", to: "net.GND" }),
  h("trace", { from: ".J1 > .pin1", to: "net.RF" }), h("trace", { from: ".R1 > .pin1", to: "net.RF" }),
  h("trace", { from: ".R2 > .pin1", to: "net.A" }), h("trace", { from: ".R3 > .pin1", to: "net.A" }),
  h("trace", { from: ".J1 > .pin2", to: ".R1 > .pin2" }), // packer bind only: must stay unrouted
  h("trace", { from: ".J1 > .dup2x2", to: ".R1 > .pin2" }),
  h("copperpour", { layer: "top", connectsTo: "net.GND" }),
  h("copperpour", { layer: "inner1", connectsTo: "net.GND", unbroken: true }),
  h("copperpour", { layer: "bottom", connectsTo: "net.GND" }),
))
c.on("autorouting:start", (d) => console.log("autorouting:start", JSON.stringify({ ...d, simpleRouteJson: undefined, n: d?.simpleRouteJson?.connections?.map((x) => x.name + ":" + x.pointsToConnect.length) }).slice(0, 600)))
await c.renderUntilSettled()
const cj = c.getCircuitJson()
const types = {}
for (const e of cj) types[e.type] = (types[e.type] ?? 0) + 1
console.log(types)
for (const e of cj) if (["pcb_component", "pcb_keepout", "pcb_via"].includes(e.type) || e.type.includes("error")) console.log(JSON.stringify(e).slice(0, 330))
for (const e of cj) if (e.type === "pcb_smtpad" && e.pcb_component_id === cj.find((x) => x.type === "source_component" && x.name === "J1") && 0) console.log(e)
const j1 = cj.find((x) => x.type === "source_component" && x.name === "J1").source_component_id
const pc = cj.find((x) => x.type === "pcb_component" && x.source_component_id === j1).pcb_component_id
for (const e of cj) if (e.type === "pcb_smtpad" && e.pcb_component_id === pc) console.log("J1 pad", e.port_hints, e.x.toFixed(3), e.y.toFixed(3), e.width, e.height)
for (const e of cj) if (e.type === "pcb_trace") console.log("trace", e.source_trace_id, e.route.length, JSON.stringify(e.route.filter((_, i, a) => i === 0 || i === a.length - 1).map((p) => [p.x.toFixed(2), p.y.toFixed(2), p.layer, p.width])))
for (const e of cj) if (e.type === "pcb_copper_pour") console.log("pour", e.layer, e.shape, Object.keys(e).join(","))
