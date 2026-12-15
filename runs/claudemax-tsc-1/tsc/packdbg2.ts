// Run a dumped pack input through PackSolver2 (debug copy), report the failing component and reasons.
import { PackSolver2 } from "./dbg/calc-packing.js"
import fs from "node:fs"
const pi = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
;(globalThis as any).__PACKDBG = []
const stat = pi.components.filter((c: any) => c.isStatic)
const obstacles = [...(pi.obstacles ?? [])]
for (const s of stat) if (s.courtyard) obstacles.push({ obstacleId: s.componentId, absoluteCenter: { x: s.center.x + s.courtyard.offsetFromCenter.x, y: s.center.y + s.courtyard.offsetFromCenter.y }, width: s.courtyard.width, height: s.courtyard.height })
const solver = new PackSolver2({ ...pi, obstacles, components: pi.components.filter((c: any) => !c.isStatic) })
solver.solve()
console.log("failed", solver.failed, "packed", solver.packedComponents.length, "of", pi.components.length)
const sub: any = solver.activeSubSolver
if (sub) {
  const comp = sub.componentToPack
  console.log("failing", comp.componentId, "pads", comp.pads.length, "crt", JSON.stringify(comp.courtyard))
  const rej = sub.rejectedCandidates ?? []
  const why: Record<string, number> = {}
  for (const r of rej) { const k = r.gapDistance === -1 ? "bounds" : "overlap"; why[k] = (why[k] ?? 0) + 1 }
  const dbg = (globalThis as any).__PACKDBG.filter((d: any) => d.comp === comp.componentId)
  for (const d of dbg) why["sub:" + d.err] = (why["sub:" + d.err] ?? 0) + 1
  console.log("rejections", rej.length, why, "candidates ok", sub.candidateResults?.length)
}
