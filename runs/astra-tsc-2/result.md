# SOM-C1 · astra-tsc-2

**The board passed all enabled KiCad 10.0.5 design checks.** All 315 initial connections are resolved. The saved board has **0 unconnected items, 0 errors, 0 warnings and 0 schematic parity differences**. The project settings match the input byte for byte. The original ignored checks remain listed in the [DRC record](drc.json).

[Board](out/c1.kicad_pcb) · [Project](out/c1.kicad_pro) · [Copper overlay](combined.png) · [Top render](top3d.png) · [Assembly map](assembly.png) · [DRC](drc.json)

| Measure | Result |
|---|---|
| Outline | 33 × 31 mm · 1,023 mm² |
| Stack | Six layers · 1.6 mm · JLC06161H-3313 |
| Placement | All 78 footprints on top · 13 marked DNP |
| J20 | 56 castellations at 1.27 mm pitch · six bottom ground lands |
| Closest courtyard to inner castellation edge | 0.540 mm |
| Copper | 892.954 mm in 775 segments · 0.100–0.500 mm wide |
| Through vias | 175 at 0.30/0.15 mm · 68 ground vias including 30 stitches |
| Decoupling median | 2.898 mm for 23 capacitors · 3.028 mm for the populated subset |
| Elapsed to report | 1 h 18 min 31 s · 4,711 s |
| Paid routing services | $0.00 · no heyPCB spend |

## RF and power

All six RF50 nets use 0.199 mm F.Cu traces with a nominal 0.150 mm ground-pour gap. In1.Cu carries one ground polygon and no routed tracks. All 1,869 samples across the track centers and both edges fell over filled ground at intervals of at most 0.020 mm. The U.FL keepouts, component pads and matching network interrupt the side copper locally. A field solver or fab coupon would be needed to confirm 50 Ω.

| RF50 net | Copper length (mm) | Vias |
|---|---:|---:|
| `LTE_ANT` | 2.450 | 0 |
| `GNSS_ANT` | 2.261 | 0 |
| `HOST_RF` | 1.650 | 0 |
| `RF_MATCH1` | 1.775 | 0 |
| `RF_MATCH2` | 1.800 | 0 |
| `BLE_UFL` | 2.200 | 0 |

The 2.4 GHz series route totals 4.725 mm of trace along the straight inductor chain. Including the three 0.900 mm shunt branches, LTE and GNSS, the six RF nets total 12.136 mm. These lengths exclude component internals.

VIN has 0.500 mm main traces and an In2.Cu pour. The 1.8 V rail uses In3.Cu and a local connection between supply taps. These layers also carry signals. The 0.300 mm switch trace is 1.175 mm long. Both crystals route on top without vias. The USB lines run 11.249 and 11.218 mm with one via each. The In4.Cu return-plane gaps at the ends correspond to the via and castellated land clearances. The 0.031 mm difference is geometric. Differential impedance and timing remain unverified.

The decoupling metric measures straight-line distance from each capacitor’s pad 1 to the nearest IC pad on the same supply net, center to center. The set includes VIN, VDD_HOST_1V8, MODEM_IO_1V8, SIM1_VOUT, HOST_DECA and HOST_DECD. RF, reset and SIM signal filters are excluded. C7 is the farthest at 6.430 mm. [Measurements](verification.json) list each capacitor and its comparison pin.

## Visual verdict

- U3 fills the left half, with its input capacitors along the outer edge and the buck stage below it.
- The three U.FL footprints line the upper edge. J10 and J2 show bare lands in the base assembly render.
- The host, crystals and flash fit in a tight right-hand column. Small passives here are easier to identify on the assembly map.

## Method and limitations

Tscircuit 0.0.3350 placed the parts with core’s grid layout and PackSolver2. Only J20 was pinned. The bundled `@tscircuit/krt-wasm` autorouter solved the routes. Its first pass left opens, so the adapter varied packing clearance, requested package escapes, grouped the USB pair and retried conflicting nets. Tscircuit’s pour and via-stitch solvers provided the zones and ground stitching.

The exporter kept the input footprints, transformed their keepouts and hid conflicting or obscured reference fields. The audit matched all 540 pad records, all tracks and all vias. The final KiCad refill used editable zone definitions. Packing replay matched all 78 transforms. Export replay reproduced the board byte for byte. The copper overlay makes the pours translucent. The top render uses the supplied model envelopes and base BOM.

**Fabrication review remains necessary.** The minimum courtyard gap is 0.030 mm. No via drill intersects a pad, though six same-net annuli touch pad envelopes. The smallest modeled drill-edge margin is 0.065 mm. Confirm mask registration, via tenting, connector access and castellated fabrication with the supplier. Power, thermal and RF performance have not been bench tested.

## Recording and checks

[352 reconstructed frames](frames/log.jsonl) cover 73 placement groups, 243 routing steps, 30 stitching vias and six fills. Times record frame export. Isolated stitches increase the interim open count until the pours join them. [Reproduction notes](work/README.md) describe the saved solve and audit.

```sh
kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb
```
