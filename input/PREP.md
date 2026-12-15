# Contest input preparation

Completed with KiCad 10.0.5 on 2026-12-11.

| Check | Result |
| --- | ---: |
| Footprints | 78 |
| Named nets | 126 |
| Net records including the empty net 0 | 127 |
| Unconnected ratsnest connections | 315 |
| Schematic parity issues | 0 |
| Copper segments | 0 |
| Vias | 0 |
| Copper arcs | 0 |
| Zones | 0 |
| Board drawings | 0 |
| Edge.Cuts objects | 0 |
| Bottom-side footprints | 0 |
| Footprints with nonzero rotation | 0 |

`prep.py` edits `hardware/c1/c1.kicad_pcb` in place. All footprints are on
the top side at zero rotation, sorted by descending bounding-box area without
text, with reference as the tie-breaker. The grid has nine columns, read left
to right and then top to bottom. Each cell accommodates the largest footprint
including visible text, plus 4 mm spacing. Footprint bounds start at x = 65 mm;
all footprint origins and geometry satisfy x >= 60 mm.

The initial board still contained 1,191 tracks/vias, 12 zones, and 23 board
drawings. These were removed. Footprint-internal graphics and text remain.
The Edge.Cuts layer declaration remains in the layer table, with no objects
on that layer.

The script checked the saved file's stackup, setup/design settings, layer
definitions, net definitions, and pad-to-net assignments against the original.
The project file, including its net classes, remained byte-for-byte unchanged.
A second script run produced a byte-identical PCB file.

Verification and exports:

```sh
./prep.py
kicad-cli pcb drc --schematic-parity --format json -o prep-drc.json hardware/c1/c1.kicad_pcb
kicad-cli sch export netlist -o hardware/c1/c1.net hardware/c1/c1.kicad_sch
kicad-cli pcb export svg --layers F.Cu,F.SilkS,F.Fab --page-size-mode 2 --exclude-drawing-sheet --mode-single -o parked.svg hardware/c1/c1.kicad_pcb
```

`prep-drc.json` records zero parity issues and 315 unconnected items. Its only
other violation is `invalid_outline`, expected because the brief requires
removing the outline. Existing project DRC exclusions were retained.

`hardware/c1/c1.net` is the regenerated schematic netlist. `parked.png` is
the inspected 3,000-pixel-wide render of `parked.svg`, rasterized with CairoSVG.
The script includes assertions for the counts, footprint placement, and
preservation checks. No fabrication-readiness claim is made for this deliberately
unplaced, unrouted board.
