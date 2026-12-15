// probe: how tscircuit names ports for odd pad numbers, bottom-layer mirroring, courtyard
import { RootCircuit } from "@tscircuit/core"
import React from "react"
const h = React.createElement
const c = new RootCircuit()
const fp = h("footprint", {},
  h("smtpad", { shape: "rect", width: 0.5, height: 0.4, pcbX: -1, pcbY: 0.5, portHints: ["1"], cornerRadius: 0.1 }),
  h("smtpad", { shape: "rect", width: 0.5, height: 0.4, pcbX: 1, pcbY: 0, portHints: ["2"] }),
  h("smtpad", { shape: "rect", width: 0.5, height: 0.4, pcbX: 1, pcbY: 1, portHints: ["2_2"] }),
  h("smtpad", { shape: "circle", radius: 0.135, pcbX: 0, pcbY: 0, portHints: ["A1"] }),
  h("courtyardrect", { pcbX: 0, pcbY: 0.25, width: 3, height: 2 }),
)
const fpJ = h("footprint", {},
  h("platedhole", { shape: "pill", outerWidth: 2, outerHeight: 1, holeWidth: 0.65, holeHeight: 0.65, pcbX: -5, pcbY: 2, portHints: ["1"] }),
  h("platedhole", { shape: "pill", outerWidth: 1, outerHeight: 2, holeWidth: 0.65, holeHeight: 0.65, pcbX: 3, pcbY: -4, portHints: ["2"] }),
  h("smtpad", { shape: "rect", width: 1.5, height: 1.5, pcbX: -2, pcbY: 1, portHints: ["1_2"], layer: "top" }),
)
c.add(h("board", { width: 12, height: 10, layers: 6, pcbPack: true, pcbPackGap: 0.2, routingDisabled: true },
  h("chip", { name: "U1", footprint: fp }),
  h("chip", { name: "J20", footprint: fpJ, pcbX: 0, pcbY: 0, layer: "bottom" }),
  h("net", { name: "GND", nominalTraceWidth: 0.3 }),
  h("trace", { from: ".U1 > .pin1", to: "net.GND" }),
  h("trace", { from: ".U1 > .pin2", to: "net.GND" }),
  h("trace", { from: ".U1 > .pin2_2", to: "net.GND" }),
  h("trace", { from: ".U1 > .A1", to: ".J20 > .pin2" }),
  h("trace", { from: ".J20 > .pin1", to: "net.GND" }),
  h("trace", { from: ".J20 > .pin1_2", to: "net.GND" }),
))
await c.renderUntilSettled()
const cj = c.getCircuitJson()
const types = {}
for (const e of cj) types[e.type] = (types[e.type] ?? 0) + 1
console.log(types)
for (const e of cj) if (["source_port", "pcb_smtpad", "pcb_plated_hole", "pcb_component", "pcb_courtyard_rect", "source_net", "source_trace", "pcb_board"].includes(e.type) || e.type.includes("error")) console.log(JSON.stringify(e))
