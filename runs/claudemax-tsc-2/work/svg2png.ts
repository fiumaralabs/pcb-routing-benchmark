// svg -> png with resvg (the only rasterizer available here); white background
import { Resvg } from "@resvg/resvg-js"
import { readFileSync, writeFileSync } from "fs"
const [src, dst, w] = process.argv.slice(2)
const svg = readFileSync(src, "utf8")
writeFileSync(dst, new Resvg(svg, { fitTo: { mode: "width", value: Number(w ?? 1600) }, background: process.env.BG ?? "white" }).render().asPng())
