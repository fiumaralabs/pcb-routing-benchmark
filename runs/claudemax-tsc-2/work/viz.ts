// circuit json -> PCB svg/png (tscircuit's own renderer) for quick looks
import { convertCircuitJsonToPcbSvg } from "circuit-to-svg"
import { Resvg } from "@resvg/resvg-js"
import { readFileSync, writeFileSync } from "fs"
const cj = JSON.parse(readFileSync(process.argv[2], "utf8")).filter((e: any) => !(e.type === "pcb_smtpad" && Math.abs(e.x ?? 0) > 50))
const svg = convertCircuitJsonToPcbSvg(cj, { width: 1400, height: 1300 } as any)
writeFileSync(process.argv[3].replace(/\.png$/, ".svg"), svg)
writeFileSync(process.argv[3], new Resvg(svg, { fitTo: { mode: "width", value: 1400 } }).render().asPng())
const comps = cj.filter((e: any) => e.type === "pcb_component")
const src = Object.fromEntries(cj.filter((e: any) => e.type === "source_component").map((e: any) => [e.source_component_id, e.name]))
console.log(comps.map((c: any) => `${src[c.source_component_id]}@(${c.center.x.toFixed(1)},${c.center.y.toFixed(1)})r${c.rotation}`).join(" "))
