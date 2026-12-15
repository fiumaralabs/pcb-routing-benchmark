// Replicates core's top-layer pack pass on a dumped packInput to see which part fails and why.
import { PackSolver2 } from "./dbg/calc-packing.js"
import fs from "node:fs"
const pi = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
const j20 = pi.components.find((c: any) => c.isStatic)
const others = pi.components.filter((c: any) => !c.isStatic)
const ref = { ...j20, componentId: "network_reference_" + j20.componentId, isStatic: true, courtyard: { offsetFromCenter: { x: 0, y: 0 }, width: 1e-6, height: 1e-6 } }
const obstacles = j20.pads.filter((p: any) => p.padId.startsWith("pcb_plated_hole")).map((p: any) => ({ obstacleId: "x" + p.padId, absoluteCenter: p.absoluteCenter, width: p.size.x, height: p.size.y }))
;(globalThis as any).__PACKDBG = []
const solver = new PackSolver2({ ...pi, obstacles, components: [ref, ...others] })
solver.solve()
console.log("failed", solver.failed, solver.error, "packed", solver.packedComponents.length)
const sub: any = solver.activeSubSolver
if (sub) {
  console.log("failing comp", sub.componentToPack?.componentId, JSON.stringify(sub.componentToPack?.courtyard))
  const rej = sub.rejectedCandidates ?? []
  const byGap: Record<string, number> = {}
  for (const r of rej) byGap[r.gapDistance === -1 ? "bounds" : r.gapDistance < 0.86 ? "overlap/gap" : "other"] = (byGap[r.gapDistance === -1 ? "bounds" : r.gapDistance < 0.86 ? "overlap/gap" : "other"] ?? 0) + 1
  console.log("rejected", rej.length, byGap, "queued segs", sub.queuedOutlineSegments?.length)
  for (const r of rej.slice(0, 12)) console.log(JSON.stringify({ rot: r.rotation, pos: r.optimalPosition, gap: r.gapDistance, seg: r.segment }))
}
const dbg = (globalThis as any).__PACKDBG.filter((d: any) => d.comp === sub?.componentToPack?.componentId)
const errs: Record<string, number> = {}
for (const d of dbg) errs[d.err] = (errs[d.err] ?? 0) + 1
console.log("subsolver failures", dbg.length, errs)
console.log(JSON.stringify(dbg.slice(0, 5)))
console.log("outlines", sub?.outlines?.length, sub?.outlines?.map((o: any) => o.length))
const far = (sub?.rejectedCandidates ?? []).filter((r: any) => Math.max(Math.abs(r.segment[0].x), Math.abs(r.segment[0].y)) > 5)
console.log("far rejections", far.length)
const seen = new Set()
for (const r of far) { const k = JSON.stringify(r.segment); if (seen.has(k)) continue; seen.add(k); if (seen.size > 14) break; console.log(JSON.stringify({ rot: r.rotation, pos: r.optimalPosition, gap: r.gapDistance, seg: r.segment })) }
