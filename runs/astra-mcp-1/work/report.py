"""Write the two submission reports from the completed checks."""
import json,time
from pathlib import Path
metrics=json.loads(Path('logs/metrics.json').read_text())
elapsed=round(time.time()-float(Path('logs/start').read_text()))
minutes,seconds=divmod(elapsed,60)
verdict=[
 'The modem shield fills the left half, with two bulk capacitors and four bypass parts in a straight bank beside VIN.',
 'The three antenna feeds are easy to follow, and the pin 1 dot stands clear of the castellations.',
 'The passives between the modem and the host leave the least room for hand rework.'
]
can='KiCad MCP placed and rotated footprint groups, drew the outline, positioned labels, wrote traces and vias, and filled priority zones. It also let me remove individual copper items by UUID.'
limits='The trace command works one layer at a time. I planned paths and layer changes separately, then issued explicit trace and via calls. Via placement accepted points inside U.FL keepouts, so I moved those returns outside the keepouts after DRC. I refilled the zones and added ground connections where isolated copper remained.'
rf_note='The saved geometry meets the RF50 width and nominal clearance targets. Confirm impedance against the fabrication stack and tune the assembled RF paths before release.'
fab_note='Check the provisional U3 land pattern and confirm via tenting with the fabricator. The nearest via drill edge is 0.100 mm from same-net pad U5.42.'
metrics.update(status='complete',wall_clock_seconds=elapsed,wall_clock_approximate=True,
 time_basis='Elapsed time from the run clock to report generation, including rendering and checks. The final placement adjustment is recorded in frame 260.',
 cost_basis='heyPCB was not used. Model and local compute costs were not metered.',
 visual_verdict=verdict,
 tool={'name':'KiCad MCP','board_edits':'Only KiCad MCP changed the board. No GUI or Freerouting was used.','capabilities':can,'limitations':limits,'routing_method':'Manual centerlines plus offline geometric clearance checks and a grid search for selected routes. All board writes used MCP.','blocker':None},
 rf_method='Top-layer segment lengths include the three matching network shunts in the per-net totals. Mainline lengths exclude shunts and component bodies. Coverage compares buffered traces with the saved In1 ground fill and checks drill positions.',
 review_items=[rf_note,fab_note],
 files={'combined':'combined.png','top':'top3d.png','decoupling':'decoupling.csv','frame_log':'frames/log.jsonl','last_frame':'frames/0260.svg'})
Path('result.json').write_text(json.dumps(metrics,indent=2,ensure_ascii=False)+'\n')
md=f"""# SOM-C1 layout

**315 initial connections routed.** KiCad {metrics['kicad_version']} found **0 unconnected items, 0 errors, 0 warnings and 0 schematic parity issues**. Both the [saved board check](drc.json) and the [independent zone refill check](logs/drc-refill.json) passed with all severities enabled. The latter also checked all track errors. The project rules and schematic sheets are unchanged.

[Board](out/c1.kicad_pcb) · [Project](out/c1.kicad_pro) · [Copper and placement](combined.png) · [Top render](top3d.png) · [Measurements](result.json)

## Visual verdict

1. {verdict[0]}
2. {verdict[1]}
3. {verdict[2]}

## Board and routing

| Measure | Result |
| --- | --- |
| Outline | 33 × 31 mm rectangle on Edge.Cuts, 1,023 mm² |
| Stack | Six copper layers, 1.6 mm, supplied JLC06161H-3313 stack |
| Population | 78 footprints on top, none underneath. The base BOM includes J20 and leaves 13 BLE and GNSS entries unpopulated. |
| Edge contacts | J20 retained with 14 per side at 1.27 mm pitch. All 56 signals match the [pin map](docs/c1/pin-map.md). The six bottom GND lands also remain. |
| Closest courtyard | 0.520 mm from L1 to J20 pin 14, measured between bounding boxes. The minimum is 0.500 mm. |
| Tracks | {metrics['track_length_mm']:.3f} mm across {metrics['segments']} straight segments. This excludes via barrels, pads and pours. Minimum width is 0.100 mm. |
| Layers with traces | F.Cu 360.278 mm, In3.Cu 220.533 mm and B.Cu 197.732 mm |
| Vias | 183 through vias, 0.30 mm diameter and 0.15 mm drill. GND uses 107, VIN uses 7, host 1.8 V uses 19 and other nets use 50. |
| USB | D+ 9.656 mm and D− 9.627 mm, a 0.029 mm difference. Both stay on F.Cu at 0.150 mm width with no vias. |
| Recording | [260 original exports](frames/log.jsonl) across 66 placement, 178 routing and 16 pour steps. No frames were reconstructed. |
| Time and cost | Approximately {minutes} min {seconds:02d} s through report generation. The final frame was at 45 min 51 s. heyPCB spend was $0. Model and local compute costs were unmetered. |

## RF launches

| Path | RF50 nets | Mainline copper | Copper including branches | Signal vias |
| --- | --- | ---: | ---: | ---: |
| LTE · U3.35 to J1 | LTE_ANT | 3.396 mm | 3.396 mm | 0 |
| GNSS · U10.B9 to J10 | GNSS_ANT | 1.792 mm | 1.792 mm | 0 |
| 2.4 GHz · U5.31 to J2 | HOST_RF, RF_MATCH1, RF_MATCH2, BLE_UFL | 5.124 mm | 7.914 mm | 0 |

All six nets use **0.199 mm F.Cu traces** with a nominal **0.150 mm ground gap**. Each net measured about 0.1505 mm at its closest point to the filled front ground pour. The gap varies at pads and connector keepouts. The In1 ground fill covers the full projected trace area, with no drill intersections. Three 0.930 mm capacitor branches account for the difference in the 2.4 GHz totals. Lengths exclude component bodies.

These are geometry checks. No field simulation or bench measurement was performed. {rf_note}

## Power, bypass and fabrication

In1 and In4 are dedicated ground planes. In2 distributes 1.8 V and has a separate VIN region. Local top pours reinforce the supply paths. A 0.72 mm VIN bus links the bulk capacitors with 0.55 mm taps to U3.42 and U3.43. The buck stage sits in the lower left beside the output capacitor. The two host crystals sit above and below U5 with direct top-layer traces.

The [23 supply and bypass capacitors](decoupling.csv) have a **{metrics['decoupling_median_mm']:.3f} mm median** from the supply pad center to the nearest IC pad center on that net. This includes bulk, regulator and optional capacitors. Assigning C32 to its intended U5.22 pin gives {metrics['decoupling_assigned_median_mm']:.3f} mm. C26 is farthest at 5.105 mm from SIM1_VOUT on U3.14. These are straight-line distances.

No via annulus overlaps a surface-mount pad. The board specifies tenting on both sides. {fab_note}

## Tool experience and review files

{can}

{limits}

I planned critical routes by hand and used offline geometry checks and a grid search for selected remaining connections. All board edits went through KiCad MCP. I used the CLI and read-only pcbnew for checks, exports and rendering. There is no outstanding blocker.

The top render shows the base BOM. The [combined view](combined.png) uses translucent fills and a color key to keep inner routing visible. [Frame 0260](frames/0260.svg) preserves the unmodified final KiCad export.
"""
Path('result.md').write_text(md)
