#!/bin/zsh
# copy the MCP server's per-save backups (pre-save states) + the current board into snaps/ (chronological names)
W=/benchmark/runs/fable-mcp-1
cd $W
for f in out/.mcp-backups/c1.kicad_pcb.*; do t=${f##*kicad_pcb.}; [ -e snaps/$t.kicad_pcb ] || cp $f snaps/$t.kicad_pcb; done
ls snaps | grep -c kicad_pcb
