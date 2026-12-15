// packdbg.mjs — replay a captured PackSolver2 input and report where it fails
import { PackSolver2 } from "calculate-packing"
import fs from "node:fs"
const inp = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
const s = new PackSolver2(inp)
let last
while (!s.solved && !s.failed) { s.step(); if (s.activeSubSolver) last = s.activeSubSolver }
console.log("failed", s.failed, s.error, "packed", s.packedComponents.length, "of", inp.components.length, "iterations", s.iterations)
if (s.failed && last) {
  console.log("failing component", last.componentToPack?.componentId, "segments", last.queuedOutlineSegments?.length, "candidates", last.candidateResults?.length, "rejected", last.rejectedCandidates?.length)
  const r = last.rejectedCandidates ?? []
  for (const x of r.slice(0, 400)) if (Math.abs(x.optimalPosition.x) < 8 && Math.abs(x.optimalPosition.y) < 7) console.log(x.rotation, x.optimalPosition.x.toFixed(3), x.optimalPosition.y.toFixed(3), "gapDistance", x.gapDistance, JSON.stringify(x.segment))
  console.log("outside-range rejects", r.filter((x) => !(Math.abs(x.optimalPosition.x) < 8 && Math.abs(x.optimalPosition.y) < 7)).length)
}
