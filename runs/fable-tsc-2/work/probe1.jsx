import { RootCircuit } from "@tscircuit/core"
import React from "react"
const h = React.createElement
const fpA = h("footprint", {},
  h("smtpad", { shape: "rect", width: 0.56, height: 0.62, pcbX: -0.48, pcbY: 0, portHints: ["pin1"], cornerRadius: 0.1 }),
  h("smtpad", { shape: "rect", width: 0.56, height: 0.62, pcbX: 0.48, pcbY: 0, portHints: ["pin2"] }),
  h("courtyardrect", { pcbX: 0, pcbY: 0, width: 1.9, height: 1.02 }),
)
const row = h("footprint", {},
  h("platedhole", { shape: "pill", outerWidth: 2, outerHeight: 1, holeWidth: 0.65, holeHeight: 0.65, pcbX: 0, pcbY: 1, portHints: ["pin1"] }),
  h("platedhole", { shape: "pill", outerWidth: 2, outerHeight: 1, holeWidth: 0.65, holeHeight: 0.65, pcbX: 0, pcbY: -1, portHints: ["pin2"] }),
)
const circuit = new RootCircuit()
circuit.add(
  h("board", { width: "10mm", height: "10mm", layers: 6, routingDisabled: true },
    h("group", { name: "G", width: "8mm", height: "8mm", pcbPackGap: "0.1mm" },
      h("chip", { name: "JL", footprint: row, layer: "bottom", pcbX: -5, pcbY: 0, pcbMarginX: 0.4 }),
      h("chip", { name: "C1", footprint: fpA }),
      h("chip", { name: "C2", footprint: fpA }),
      h("chip", { name: "R1", footprint: fpA }),
    ),
    h("trace", { from: ".C1 > .pin1", to: ".JL > .pin1" }),
    h("trace", { from: ".C1 > .pin2", to: "net.GND" }),
    h("trace", { from: ".C2 > .pin2", to: "net.GND" }),
    h("trace", { from: ".C2 > .pin1", to: ".R1 > .pin1" }),
    h("trace", { from: ".R1 > .pin2", to: ".JL > .pin2" }),
  ))
await circuit.renderUntilSettled()
const cj = circuit.getCircuitJson()
const types = {}
for (const e of cj) types[e.type] = (types[e.type] || 0) + 1
console.log(types)
for (const e of cj) if (/error|warning/.test(e.type)) console.log(e.type, e.message)
for (const e of cj) if (e.type === "pcb_component") console.log(JSON.stringify(e))
for (const e of cj) if (e.type === "pcb_plated_hole" || e.type === "pcb_smtpad" || e.type === "pcb_courtyard_rect" || e.type === "pcb_group") console.log(JSON.stringify(e))
