// sweep.mjs — pack-only runs of gen.mjs over packer settings (gap, tie order, hint traces, strategy); placement stays tscircuit's.
// usage: bun sweep.mjs   -> sw/vNNN.json + sw/index.json ; compare with: for f in sw/v*.json; bun pm.mjs $f
import fs from "node:fs"
const ICS = "U3 U5 U10 U8 U1 Q1 Y1"
const DECAPS = "C31 C32 C33 C34 C36 C37 C39 C35 C4 C5 C6 C7 C22 C1 C26 C81 C80 C43 C8 L1 C9 C30 C2 C3 Y2 L3 FB2 C44 C45"
const CHAIN = "L4 C40 L5 C41 L6 C42"
const REST = "R21 R22 R23 C23 C24 C25 R24 R25 R26 C27 C28 C29 R27 R66 R67 R68 R69 R70 R71 R72 R73 R74 R75 R30 R31 R32 R33 R34 R80 R81 R90 R91"
const variants = []
const D2 = DECAPS.split(" ").filter((r) => !"L1 C8 C9 Y2 C44 C45 L3 FB2".split(" ").includes(r)).join(" ")
const XT = "Y2 C44 C45 L3 FB2", SW = "L1 C8 C9"
for (const gap of [0.1, 0.12, 0.15, 0.18, 0.2, 0.22, 0.25])
  for (const ufl of ["J1 J10 J2", "J2 J1 J10"])
    for (const bind of [true, false])
      for (const [oname, two] of Object.entries({ xsc: `${XT} ${SW} ${CHAIN} ${D2}`, cxs: `${CHAIN} ${XT} ${SW} ${D2}`, xsd: `${XT} ${SW} ${D2} ${CHAIN}` }))
        variants.push({ gap, bind, order: `${ICS} ${ufl} ${two} ${REST}`.split(" "), board: {}, _: { ufl, chainFirst: oname, strat: null } })
fs.mkdirSync("sw2", { recursive: true })
const index = {}
let next = 0
const worker = async () => {
  while (next < variants.length) {
    const i = next++
    const { _, ...cfg } = variants[i]
    const out = `sw2/v${String(i).padStart(3, "0")}`
    index[out] = { gap: cfg.gap, bind: cfg.bind, ..._ }
    const p = Bun.spawn(["bun", "gen.mjs", JSON.stringify({ ...cfg, out })], { stdout: Bun.file(out + ".log"), stderr: Bun.file(out + ".err") })
    await p.exited
  }
}
await Promise.all(Array.from({ length: 12 }, worker))
fs.writeFileSync("sw2/index.json", JSON.stringify(index, null, 1))
console.log("done", variants.length)
