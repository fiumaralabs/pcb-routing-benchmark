// Quick PCB preview of a circuit JSON with tscircuit's own renderer.
import { convertCircuitJsonToPcbSvg } from "circuit-to-svg"
import fs from "node:fs"
const cj = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
fs.writeFileSync(process.argv[3], convertCircuitJsonToPcbSvg(cj, { width: 1400, height: 1300 } as any))
