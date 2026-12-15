import { PackSolver2 } from "calculate-packing"
import fs from "node:fs"
const pi = JSON.parse(fs.readFileSync(process.argv[2], "utf8"))
console.log(pi.components.slice(0, 3).map((c: any) => ({ id: c.componentId, rot: c.availableRotationDegrees, ccw: c.ccwRotationOffset, center: c.center, crt: c.courtyard })))
const s = new PackSolver2(pi)
s.solve()
console.log("failed", s.failed, s.error)
for (const c of s.packedComponents) console.log(c.componentId, c.center.x.toFixed(2), c.center.y.toFixed(2), c.ccwRotationOffset)
