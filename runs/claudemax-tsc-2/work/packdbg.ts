import { PackSolver2 } from "calculate-packing"
import { readFileSync } from "fs"
const inp = JSON.parse(readFileSync(process.argv[2], "utf8"))
const gap = Number(process.argv[3] ?? inp.minGap)
const j20 = inp.components.find((c: any) => c.isStatic)
const others = inp.components.filter((c: any) => !c.isStatic)
const castObs = j20.pads.filter((p: any) => p.padId.startsWith("pcb_plated_hole")).map((p: any) => ({
  obstacleId: "x_" + p.padId, absoluteCenter: p.absoluteCenter ?? { x: j20.center.x + p.offset.x, y: j20.center.y + p.offset.y },
  width: p.size.x, height: p.size.y }))
const solverInput = { ...inp, minGap: gap, obstacles: castObs,
  components: [{ ...j20, componentId: "network_reference_J20", isStatic: true,
    courtyard: { offsetFromCenter: { x: 0, y: 0 }, width: 1e-6, height: 1e-6 } }, ...others] }
const s: any = new PackSolver2(solverInput as any)
let i = 0
while (!s.solved && !s.failed && i < 5e6) { s.step(); i++ }
console.log("solved", s.solved, "failed", s.failed, s.error, "packed", s.packedComponents.length, "steps", i)
const sub = s.activeSubSolver
if (sub) {
  console.log("failing component", sub.componentToPack?.componentId, "candidates", sub.candidateResults?.length, "rejected", sub.rejectedCandidates?.length)
  const kinds: Record<string, number> = {}
  for (const r of sub.rejectedCandidates ?? []) kinds[String(r.gapDistance === -1 ? "bounds" : r.gapDistance < 0 ? "overlap" : "gap")] = (kinds[String(r.gapDistance === -1 ? "bounds" : r.gapDistance < 0 ? "overlap" : "gap")] ?? 0) + 1
  console.log(kinds, "segments", sub.queuedOutlineSegments?.length)
}
if (sub) {
  const rc = sub.rejectedCandidates ?? []
  const c = sub.componentToPack
  console.log("comp courtyard", JSON.stringify(c.courtyard), "pads", c.pads.length)
  for (const r of rc.filter((_: any, k: number) => k % 40 === 0)) console.log(JSON.stringify({ seg: r.segmentIndex, rot: r.rotation, pos: r.optimalPosition, gap: r.gapDistance }))
}
if (sub) {
  const rc = sub.rejectedCandidates ?? []
  console.log("---- segs with |y|<2 and x<-5")
  for (const r of rc) if (Math.abs(r.optimalPosition?.y) < 2 && r.optimalPosition?.x < -5 && r.rotation === 0) console.log(JSON.stringify({ seg: r.segmentIndex, s: r.segment.map((p: any) => [p.x.toFixed(2), p.y.toFixed(2)]), pos: r.optimalPosition, gap: r.gapDistance }))
  const ob = s.obstacles?.length, out = s.outlines?.length
  console.log("obstacles", ob)
}
