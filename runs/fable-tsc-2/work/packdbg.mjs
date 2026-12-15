// debug helper: re-run tscircuit's PackSolver2 on the captured input and report where it stops
import fs from "fs"
import { PackSolver2 } from "calculate-packing"
const input = JSON.parse(fs.readFileSync(process.argv[2]))
console.log(Object.keys(input), "components", input.components.length, "obstacles", input.obstacles?.length, "bounds", JSON.stringify(input.bounds), "minGap", input.minGap, input.packOrderStrategy, input.packPlacementStrategy, "wc", input.weightedConnections?.length)
const s = new PackSolver2(input)
s.solve()
console.log("failed", s.failed, s.error, "packed", s.packedComponents.length, "unpacked", s.unpackedComponentQueue?.length)
for (const c of s.packedComponents) if (!c.componentId.startsWith("network_reference")) console.log(c.componentId, c.center.x.toFixed(2), c.center.y.toFixed(2), c.ccwRotationOffset ?? c.ccwRotationDegrees)
console.log("next", s.unpackedComponentQueue?.[0]?.componentId, JSON.stringify(s.unpackedComponentQueue?.[0]?.courtyard))
