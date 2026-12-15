// C1 SoM as a tscircuit circuit: netlist + footprints come from work/board.json
// (dumped from the contest's input board). Placement = tscircuit pcbPack,
// routing = tscircuit's local capacity autorouter. Only J20 is pinned.
//   bun run c1.tsx <config.json> <outdir>
import { Circuit } from "@tscircuit/core"
import { CircuitJsonToKicadPcbConverter } from "circuit-json-to-kicad"
import { readFileSync, writeFileSync, mkdirSync } from "fs"
import { PackSolver2 } from "calculate-packing"

const cfg = JSON.parse(readFileSync(process.argv[2], "utf8"))
const outDir = process.argv[3]

// ponytail: PackSolver2 hardcodes MAX_ITERATIONS = 3e5, which runs out ~2 parts
// short on this 77-part board. Raise the budget only; the algorithm is untouched.
const packBudget = cfg.packIters ?? 2e6
const step0 = (PackSolver2.prototype as any).step
;(PackSolver2.prototype as any).step = function () {
  this.MAX_ITERATIONS = packBudget
  return step0.call(this)
}
mkdirSync(outDir, { recursive: true })
const data = JSON.parse(readFileSync(new URL("./board.json", import.meta.url), "utf8"))

// tscircuit net names must be identifiers; keep a map back to KiCad names.
const netId: Record<string, string> = {}
const used = new Set<string>()
for (const name of Object.keys(data.nets)) {
  if (!name || name.startsWith("unconnected-")) continue
  let id = name.replace(/^\//, "").replace(/[^A-Za-z0-9]+/g, "_").replace(/^_+|_+$/g, "")
  if (/^[0-9]/.test(id)) id = "N_" + id
  while (used.has(id)) id += "_"
  used.add(id)
  netId[name] = id
}

const saved: Record<string, any[]> = {}
for (const [i, f] of Object.entries(cfg.savedPaths ?? {})) saved[i] = JSON.parse(readFileSync(f as string, "utf8"))

const RF = new Set(Object.keys(data.nets).filter((n) => data.nets[n].startsWith("RF50")))
const POWER = new Set(["VIN", "VDD_HOST_1V8", "/Power/U1_SW"])

const pinMap: Record<string, Record<string, string>> = {} // ref -> pinN -> pad number
const ncNets: string[] = []            // one net per no-connect pad: router then treats it as a foreign obstacle
const rfPins: Record<string, string[]> = {}  // RF net -> [".REF > .pinN", ...] (routed as explicit no-via traces)
// Pack order (first_to_last): each IC immediately
// followed by its own decoupling / RF / crystal parts, so the greedy packer
// gives those the spots next to the IC pins before anything else claims them.
const order: string[] = cfg.order ?? []
const rank = (r: string) => (order.includes(r) ? order.indexOf(r) : order.length)
data.footprints.sort((a: any, b: any) => rank(a.ref) - rank(b.ref))

const chips = data.footprints.map((fp: any) => {
  const isJ20 = fp.ref === "J20"
  const connections: Record<string, string> = {}
  pinMap[fp.ref] = {}
  const pads = fp.pads.map((p: any, i: number) => {
    const pin = `pin${i + 1}`
    pinMap[fp.ref][pin] = p.num
    if (cfg.rfTraces && RF.has(p.net)) {
      ;(rfPins[p.net] ??= []).push(`.${fp.ref} > .${pin}`)
      // keep the KiCad net name on the first pin; explicit traces join the rest
      if (rfPins[p.net].length === 1) connections[pin] = `net.${netId[p.net]}`
    } else if (netId[p.net]) connections[pin] = `net.${netId[p.net]}`
    else if (cfg.ncNets !== false && fp.ref !== "J20") {
      const nc = `NC_${fp.ref}_${pin}`
      ncNets.push(nc)
      connections[pin] = `net.${nc}`
    }
    // KiCad y points down, tscircuit y points up. J20 sits on the "bottom" in
    // the tscircuit model (see below), which mirrors x: pre-mirror it.
    const sx = isJ20 && cfg.j20Bottom ? -1 : 1
    if (p.pth) {
      // Castellation: model its in-board half plus the 0.5 mm keep-in as one
      // all-layer land (1.0 wide, castDepth deep from the edge). Traces end
      // inside the real pad, parts stay out of the keep-in; the real J20
      // footprint replaces this model in KiCad.
      const depth = cfg.castDepth ?? 1.5
      const side = Math.abs(p.x) > 16 ? "x" : "y"
      const x = side === "x" ? Math.sign(p.x) * (16.5 - depth / 2) : p.x
      const y = side === "y" ? Math.sign(p.y) * (15.5 - depth / 2) : p.y
      return (
        <platedhole key={pin} shape="circular_hole_with_rect_pad" holeDiameter={0.15}
          rectPadWidth={side === "x" ? depth : 1} rectPadHeight={side === "x" ? 1 : depth}
          pcbX={sx * x} pcbY={-y} portHints={[pin]} />
      )
    }
    const layer = p.cu[0] === "B.Cu" ? (isJ20 && cfg.j20Bottom ? "top" : "bottom") : (isJ20 && cfg.j20Bottom ? "bottom" : "top")
    if (p.shape === "circle") {
      return <smtpad key={pin} shape="circle" radius={p.sx / 2} pcbX={sx * p.x} pcbY={-p.y} layer={layer} portHints={[pin]} />
    }
    // rect / roundrect (as its bounding rect) / custom (as its bbox)
    const [l, t, r, b] = p.bbox
    return (
      <smtpad key={pin} shape="rect" width={r - l} height={b - t}
        pcbX={sx * (l + r) / 2} pcbY={-(t + b) / 2} layer={layer} portHints={[pin]} />
    )
  })
  if (fp.fpid.endsWith("Hirose_U.FL-R-SMT-1") && cfg.uflKeepout !== false) {
    // footprint rule area: F.Cu x -2..2, y -1.1..2.05 minus the signal-pad notch
    // (x -0.5..0.5, y 1..2.05); no tracks / vias. KiCad y is down, tscircuit up.
    // Squares only: core sizes keepouts before packing rotates the part, and a
    // square is rotation-invariant. [cx, cy, side] tiles the rule area exactly.
    for (const [x, y, a] of [[-0.95, -0.05, 2.1], [0.95, -0.05, 2.1], [-1.475, 1.525, 1.05], [-1.025, 1.525, 1.05],
                             [1.025, 1.525, 1.05], [1.475, 1.525, 1.05]]) {
      pads.push(<keepout key={`ko${x}${y}`} shape="rect" width={a} height={a} pcbX={x} pcbY={-y} layers={["top"]} />)
    }
  }
  if (fp.crtyd && !isJ20) {
    // real F.CrtYd bbox -> packer collision box (KiCad checks courtyard overlap)
    const [l, t, r, b] = fp.crtyd
    pads.push(<courtyardrect key="crtyd" width={r - l} height={b - t} pcbX={(l + r) / 2} pcbY={-(t + b) / 2} />)
  }
  if (isJ20 && cfg.j20Bottom) {
    // J20 is static; core packs it as a zero-size "network reference" at its
    // bbox centre, which would forbid any part covering the board centre.
    // An unconnected 0.1 mm marker pad far off-board moves that centre off the board
    // (it is dropped when the result is imported onto the real J20).
    pads.push(<smtpad key="refpt" shape="rect" width={0.1} height={0.1} pcbX={80} pcbY={0} layer="top" portHints={["refpt"]} />)
  }
  const fpEl = <footprint>{pads}</footprint>
  const margin = cfg.margins?.[fp.ref]
  const extra: any = {}
  if (margin) extra.pcbMarginX = extra.pcbMarginY = margin
  if (isJ20) {
    return <chip key="J20" name="J20" footprint={fpEl} connections={connections}
      pcbX={0} pcbY={0} layer={cfg.j20Bottom ? "bottom" : "top"} />
  }
  return <chip key={fp.ref} name={fp.ref} footprint={fpEl} connections={connections} {...extra} />
})

const nets = Object.entries(netId).map(([name, id]) => {
  const props: any = {}
  if (RF.has(name)) {
    props.nominalTraceWidth = cfg.rfWidth ?? 0.199
    props.minTraceClearance = cfg.rfClearance ?? 0.15
  } else if (POWER.has(name)) {
    props.nominalTraceWidth = cfg.powerWidth ?? 0.25
    props.isPowerNet = true
  }
  if (name === "GND") props.isGroundNet = true
  // optional staged routing: a failing later stage keeps earlier stages' traces
  const ph = (cfg.netPhases ?? []).findIndex((names: string[]) => names.some((n) => n === name || (n.endsWith("*") && name.startsWith(n.slice(0, -1)))))
  if (ph >= 0) props.routingPhaseIndex = ph
  return <net key={id} name={id} {...props} />
})

const rfPhase = (cfg.netPhases ?? []).findIndex((names: string[]) => names.some((n) => RF.has(n)))
const rfTraces = Object.entries(rfPins).flatMap(([net, ports]) =>
  ports.slice(1).map((to, k) => (
    <trace key={`rf_${netId[net]}_${k}`} from={ports[k]} to={to} thickness={cfg.rfWidth ?? 0.199} maxViaCount={0}
      {...(rfPhase >= 0 ? { routingPhaseIndex: rfPhase } : {})} />
  )))
const ncNetEls = ncNets.map((n) => <net key={n} name={n} />)

const board = (
  <board width="33mm" height="31mm" layers={6}
    minTraceWidth={cfg.minTraceWidth ?? 0.1} nominalTraceWidth={cfg.traceWidth ?? 0.127}
    minViaHoleDiameter={0.15} minViaPadDiameter={cfg.viaPad ?? 0.3}
    minTraceToPadEdgeClearance={cfg.clearance ?? 0.1} minPadEdgeToPadEdgeClearance={0.1}
    minViaEdgeToPadEdgeClearance={cfg.viaClearance ?? cfg.clearance ?? 0.1} minBoardEdgeClearance={0.3}
    autorouter={cfg.autorouter ?? (cfg.viaInPad ? { preset: "auto_local", allowViaInPad: true } : "auto_local")} autorouterEffortLevel={cfg.effort ?? "1x"}
    {...(cfg.version ? { autorouterVersion: cfg.version } : {})}
    routeRemaining={cfg.routeRemaining ?? true} schematicDisabled placementDrcChecksDisabled routingDisabled={cfg.routingDisabled ?? false}>
    <group name="M" pcbPack pcbPackGap={cfg.packGap ?? 0.4} {...(cfg.noBounds ? {} : { width: `${cfg.packW ?? 30}mm`, height: `${cfg.packH ?? 28}mm` })}
      packOrderStrategy={cfg.packOrder ?? "largest_to_smallest"} {...(cfg.packPlacement ? { packPlacementStrategy: cfg.packPlacement } : {})}>
      {chips}
    </group>
    {nets}
    {ncNetEls}
    {rfTraces}
    {(cfg.netPhases ?? []).map((_: any, i: number) => {
      // per-stage rules, plus routes saved from an earlier run of this exact
      // circuit (core replays them instead of re-routing that stage)
      const p = { ...(cfg.phaseProps?.[i] ?? {}), ...(saved[i] ? { pcbTracePaths: saved[i] } : {}) }
      return Object.keys(p).length ? <autoroutingphase key={"ph" + i} phaseIndex={i} {...p} /> : null
    })}
    {(cfg.pours ?? ["inner1"]).map((l: string) => (
      <copperpour key={"pour_" + l} layer={l} connectsTo={`net.${netId[cfg.pourNets?.[l] ?? "GND"]}`}
        unbroken={(cfg.unbroken ?? ["inner1"]).includes(l)} />
    ))}
  </board>
)

const circuit = new Circuit({ platform: { schematicDisabled: true } } as any)
const t0 = Date.now()
const log = (...a: any[]) => console.log(`[${((Date.now() - t0) / 1000).toFixed(1)}s]`, ...a)
circuit.on?.("packing:end", () => log("packing done"))
circuit.on?.("autorouting:start", () => log("autorouting start"))
let lastLog = 0
circuit.on?.("autorouting:progress", (e: any) => {
  if (Date.now() - lastLog < 15000) return
  lastLog = Date.now()
  const skip = new Set(["subcircuit_id", "componentDisplayName", "routingPhaseIndex", "_actualRoutingPhaseOrderIndex", "phaseOrdinal", "type", "debugGraphics"])
  const brief = Object.fromEntries(Object.entries(e).filter(([k, v]) => !skip.has(k) && (typeof v !== "object" || v === null)))
  log("autorouting progress", JSON.stringify(brief).slice(0, 400))
})
circuit.on?.("autorouting:end", (e: any) => {
  const i = e.routingPhaseIndex
  log("autorouting:end phase", i, e.pcbTracePaths ? `${e.pcbTracePaths.length} saved paths` : `no paths (${String(e.pcbTracePathsUnavailableReason ?? "?").slice(0, 1500)})`)
  if (e.pcbTracePaths) writeFileSync(`${outDir}/phase_${i}_paths.json`, JSON.stringify(e.pcbTracePaths))
})
circuit.on?.("autorouting:error", (e: any) => log("autorouting:error phase", e.routingPhaseIndex, String(e.error?.message).slice(0, 200)))
circuit.on?.("debug:logOutput", (e: any) => {
  if (String(e.name).startsWith("packInput-") && !String(e.name).includes("circuitjson"))
    writeFileSync(`${outDir}/${e.name}.json`, JSON.stringify(e.content))
})
circuit.add(board)
try {
  await circuit.renderUntilSettled()
} catch (err: any) {
  log("RENDER ERROR", String(err?.stack ?? err).slice(0, 600))
}
const cj = circuit.getCircuitJson() as any[]
log("render done")
const types: Record<string, number> = {}
for (const e of cj) types[e.type] = (types[e.type] ?? 0) + 1
log(JSON.stringify(types))
for (const e of cj) if (e.type.endsWith("_error")) console.log(JSON.stringify(e).slice(0, 300))
writeFileSync(`${outDir}/c1.circuit.json`, JSON.stringify(cj))
writeFileSync(`${outDir}/pinmap.json`, JSON.stringify({ netId, pinMap }))
const conv = new CircuitJsonToKicadPcbConverter(cj as any)
conv.runUntilFinished()
writeFileSync(`${outDir}/tscircuit_export.kicad_pcb`, conv.getOutputString())
log("kicad export written")
