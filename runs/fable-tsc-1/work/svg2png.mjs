// svg2png.mjs in.svg out.png [width] — rasterise a kicad-cli svg
import { Resvg } from "@resvg/resvg-js"
import fs from "node:fs"
const [, , i, o, w = "2000"] = process.argv
fs.writeFileSync(o, new Resvg(fs.readFileSync(i, "utf8"), { background: "#101010", fitTo: { mode: "width", value: +w } }).render().asPng())
