// view.mjs — quick look at a circuit json: bun view.mjs run.json out.png
import { convertCircuitJsonToPcbSvg } from "circuit-to-svg"
import { Resvg } from "@resvg/resvg-js"
import fs from "node:fs"
const cj = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
const svg = convertCircuitJsonToPcbSvg(cj, { width: 1650, height: 1550, showCourtyards: true })
fs.writeFileSync(process.argv[3], new Resvg(svg, { background: "#000" }).render().asPng())
