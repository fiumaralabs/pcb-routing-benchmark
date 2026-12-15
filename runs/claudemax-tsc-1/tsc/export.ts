// tscircuit circuit JSON -> KiCad PCB via tscircuit's circuit-json-to-kicad
import { CircuitJsonToKicadPcbConverter } from "./vendor/circuit-json-to-kicad.js"
import fs from "node:fs"
const cj = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
const conv = new CircuitJsonToKicadPcbConverter(cj)
conv.runUntilFinished()
fs.writeFileSync(process.argv[3], conv.getOutputString())
console.log("wrote", process.argv[3])
