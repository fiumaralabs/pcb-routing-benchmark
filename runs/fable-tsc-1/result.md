# fable-tsc-1 — tscircuit (auto-pack + capacity autorouter)

**Not done by the brief's definition:** the board is fully placed and 100 % connected, parity 0, but KiCad DRC still
reports **81 errors** (no shorts; all spacing/keep-out class errors, listed below). Placement and all tracks/vias are
tscircuit's automatic output; nothing was moved or re-routed afterwards.

## Numbers (out/c1.kicad_pcb, `kicad-cli pcb drc --severity-all --schematic-parity` → drc.json)

| | |
|---|---|
| Completion | **0 unconnected of 315** (6 before the GND pours: the six U.FL GND pads, left to the F.Cu pour on purpose) |
| DRC errors | **81** — 58 `clearance`, 13 `items_not_allowed`, 6 `copper_edge_clearance`, 4 `track_width` (the delivered `drc.json`; KiCad re-runs on the same board give 81–83) |
| DRC warnings | 76 — 50 `silk_over_copper`, 25 `silk_overlap`, 1 `silk_edge_clearance` |
| Schematic parity | 0 |
| Board | 33 × 31 mm = 1023 mm², 6 layers, outline on Edge.Cuts, 78/78 footprints on top, no courtyard past the castellation keep-in |
| Vias / track | 207 vias (0.35/0.15 mm), 2387 segments, 2008.1 mm |
| Decoupling (cap pad → IC power pin, 23 caps) | median **6.37 mm** (min 2.34, max 15.49; 4 caps ≤ 3 mm) |
| Frames | 279 (78 place, 200 route, 1 pour), all `"reconstructed": true` |
| Wall-clock / cost | ≈ 159 min of 180 / $0 (heyPCB not used: $0) |

RF50 nets (requirement: F.Cu only, no vias, 0.199 mm):

| net | vias | length mm | width mm | layers | ok? |
|---|---|---|---|---|---|
| LTE_ANT (U3 → J1) | 0 | 4.07 | 0.199 | F.Cu | yes |
| GNSS_ANT (U10 → J10) | 2 | 4.68 | 0.199 | F.Cu, In3.Cu | no (vias) |
| HOST_RF (U5 → L4) | 2 | 9.6 | 0.1 | F.Cu, In2.Cu | no (vias, width) |
| RF_MATCH1 | 0 | 2.15 | 0.199 | F.Cu | yes |
| RF_MATCH2 | 2 | 6.33 | 0.199 | F.Cu, In3.Cu | no (vias) |
| BLE_UFL (L6 → J2) | 0 | 16.58 | 0.1 | F.Cu | no (width) |

GND pours on F.Cu, In1.Cu and B.Cu. The F.Cu pour keeps 0.15 mm from the RF nets (their class clearance), which is
the coplanar gap where the pour reaches the track; In1 is a pour, not a solid plane (the router put 232 mm of signal track on it); filled GND area: F.Cu 659, In1.Cu 832, B.Cu 870 mm² of 1023.

## Visual verdict (after looking at combined.png, combined_pours.png, top3d.png)

1. **Placement:** right at block level — modem U3 centre-left with bulk caps and the buck (U1/L1) down the left edge, host U5 and U8 on the right, GNSS U10 bottom-centre, J1 and J10 each 4 mm from their radio pin — but small parts are scattered, not grouped: decoupling caps sit 2–15 mm from their pins, the 2.4 GHz matching chain ends 8 mm short of J2, reference texts overlap.
2. **Routing:** complete and short-free, but obviously machine-made: any-angle 0.1 mm tracks zig-zagging over all six layers, 207 vias crowded around U5, signals crossing the In1 ground layer, three antenna nets dropping through vias.
3. **Not fab-ready:** 81 DRC errors (RF-class spacing 0.10–0.15 mm instead of 0.15, tracks and vias inside the U.FL keep-outs, tracks along the board edge between castellations, four 0.05 mm slivers) and no controlled-impedance RF feeds; a usable proof that the flow closes, not a board to order.

## Remaining DRC errors, exactly

- **58 × `clearance`** — every one is `Clearance violation (netclass 'RF50' clearance 0.1500 mm; actual 0.1034…0.1453 mm)`: other nets' vias/tracks/pads next to RF50 tracks or pads. Nothing is below the board minimum of 0.1 mm. The router ignores the per-net clearance.
- **13 × `items_not_allowed`** — `Items not allowed (keepout area of J10 / J2 / J1)`: 4 vias and 9 track segments inside the U.FL no-copper rule areas (SIM1_CLK_RAW, HOST_nRESET, GND, and the GNSS_ANT / LTE_ANT feeds clipping the area on their way to pad 1).
- **6 × `copper_edge_clearance`** — `Board edge clearance violation (board setup constraints edge clearance 0.2500 mm; actual 0.0000…0.2485 mm)`: mostly 1.27 mm tracks joining neighbouring same-net castellation pads along the edge (GND, VIN), one GPIO5 track on In4.
- **4 × `track_width`** — `Track width (board setup constraints min width 0.1000 mm; actual 0.0500 mm)`: four slivers on VDD_HOST_1V8 (≤ 0.24 mm long) emitted by the router.

## What tscircuit could do

- Take the netlist and the KiCad footprints converted 1:1 (import asserts every pad within 2 µm of its KiCad pad and a one-to-one net mapping; worst offset 1e-6 mm) and **place all 77 parts automatically** (`pcbPack`) inside the castellation keep-in on a board that is ~64 % full.
- **Route 100 % of the nets** on six layers in about 3 minutes per run, deterministically, with no shorts in the delivered configuration.
- Use same-net pad-to-pad `<trace>` hints to pull a part towards a specific pin during packing.
- Apply RF width 0.199 mm on 4 of 6 RF nets and keep 3 of 6 on F.Cu without vias — by luck of the search, not by rule.

## What it could not do

- **Placement is not steerable.** Pack order is fixed (pad count, descending); parts only attach along the outline of already-placed parts; there is no notion of "decoupling cap at its pin", of functional groups, or of RF-first. Nested `<group>`s lose the attraction to the castellation ring and then do not fit. 105 of 180 pack settings failed with `pcb_packing_error: Unable to pack all PCB components within the layout bounds: …`. Best decoupling median among usable placements: 6.37 mm (a 4.3 mm one pushed two courtyards 0.085 mm past the keep-in and left `/Power/U1_SW` unrouted in every run).
- **Net classes are mostly ignored by the router:** per-net clearance (RF50 0.15) not honoured → the 58 clearance errors; nominal widths only partly applied (two RF nets at 0.1 mm; power nets asked for 0.3/0.25 mm, not the class 0.5 mm, because wider did not fit, and still got 0.05 mm slivers).
- **No per-net via ban or layer lock** (`maxViaCount` on a trace is passed on but not honoured), no impedance or coplanar concept.
- **Keep-outs and edge clearance are soft:** U.FL keep-outs are crossed; `minBoardEdgeClearance` changed nothing.
- **Stricter rules break the router instead of improving the result** (same placement unless noted; *pad tolerances* = `minTraceToPadEdgeClearance` and `minViaEdgeToPadEdgeClearance`):

| setting | unconnected | errors | note |
|---|---|---|---|
| via 0.30/0.15 | 0 | 306 | 199 `hole_clearance`: 0.075 ring + 0.1 gap < 0.2 hole clearance |
| via 0.35/0.15 | 0 | 95 | 208 vias, 5 `hole_to_hole` warnings |
| **via 0.35/0.15 + `minViaHoleEdgeToViaHoleEdgeClearance 0.25` (delivered)** | **0** | **81** | 207 vias, no hole-to-hole warnings, same RF result as the row above |
| via 0.35 + 0.11 pad tolerances | 0 | 68 | 1 real short, 8 vias on RF nets |
| via 0.35 + 0.12 / 0.13 pad tolerances | 0 | 84 / 75 | 215–221 vias and 2–3 vias on BLE_UFL; not chosen for the RF nets |
| via 0.35 + 0.125 / 0.14 pad tolerances | 1 / 1 | 80 / 39 | one connection left open in each |
| via 0.35 + 0.135 pad tolerances | 0 | 60 | fewest errors of any complete run, but 230 vias and GNSS_ANT / RF_MATCH2 narrowed to 0.15 / 0.1 mm; not chosen for the RF nets |
| via 0.36 | 0 | 85 | 3 vias on RF_MATCH2 |
| via 0.35 + 0.15 pad tolerances | 0 | 559 | 121 real shorts |
| via 0.40 (other placement) | 1–7 | 564–878 | 156–199 real shorts |
| 0.16 tolerances + solid In1 plane (`unbroken`), other placement | 0 | 1138 | 32 min of routing, 828 vias, 200 shorts |
| RF nets first (`routingPhaseIndex`), other placement | – | – | `CK ran out of iterations (capacity-autorouter@0.0.1178)` |
| another placement, same settings | 147 | – | `AutorouterError: Route stitching did not reach the PCB terminal layers for "source_net_43"` — no traces returned |

- **Copper pours:** tscircuit records `pcb_copper_pour` but the fill is done by KiCad at import; tscircuit's own DRC stops with `DRC could not complete (routing): source_net_26_0: Cannot complete boolean operation`.
- **Only a final board comes back**, so the frames are a reveal reconstructed from it.

## How it was produced (everything that is not plain tscircuit defaults)

- `work/gen.mjs` builds the circuit from `c1.net` + the KiCad footprints (pad shapes, sizes, numbers 1:1; paste-only pads have no copper and are omitted).
- **J20** is pinned at the board centre as four bottom-layer strips (same 56 pads + lands, same positions) with packer margins that form the keep-in; one pinned part would have blocked the whole board for the packer. The import asserts J20 at offset 0, rotation 0.
- **Hints, no coordinates:** 23 cap-pad → IC-power-pin traces, 50 automatic "nearest same-net pad of its IC" traces for small parts, and L6.2–C42.1. All are same-net pad pairs from the netlist.
- **U.FL:** the footprint's no-copper rule area is passed as three keep-out rectangles; the U.FL GND pads get no trace and are tied by the F.Cu pour.
- **Board settings:** 33 × 31 mm, 6 layers, `pcbPackGap 0.18`, `minTraceWidth 0.1`, via 0.35/0.15, `minViaHoleEdgeToViaHoleEdgeClearance 0.25`, `routeRemaining`, `placementDrcChecksDisabled`, autorouter `auto-local`, pours on top/inner1/bottom to GND.
- **Search:** 205 pack-only runs (gap, tie order, hints, keep-in margin) and 39 routing runs started (several failed or were stopped); the delivered board is placement `sw2/v038` + route `d6`, chosen among the automatic results by KiCad DRC and the metrics above.
- **KiCad side (`work/import_kicad.py`)**: sets each input footprint to the tscircuit position/rotation, copies tracks and vias 1:1, adds the 33 × 31 outline and the three GND zones (0.1 mm clearance, solid pad connection, island removal) and lets KiCad fill them. No part moved, no track or via added or edited.
- **combined.png** shows all six copper layers with the pour fills hidden so the routing is readable; **combined_pours.png** is the same view of the delivered board with the pours.
- **Frames:** each is a partial import of the final result (parts in pack order, then traces in router output order, then pours); `t` is spread over the measured packing (≈15 s) and routing (≈184 s) times.

## Files

`out/c1.kicad_pcb` (+ project, schematics, lib tables) · `drc.json` · `combined.png` · `combined_pours.png` · `top3d.png` · `frames/0000–0278.svg` + `frames/log.jsonl` (copy: `log.jsonl`) · `result.json` · scripts and every run in `work/`, earlier boards in `t/`, `z/`, `c_*/`, logs in `logs/`.
