#!/bin/sh
# copy MCP backups (pruned by the server) into work/snap with a .kicad_pcb suffix
cd /benchmark/runs/claudemax-mcp-1
for f in out/.mcp-backups/c1.kicad_pcb.*; do t=${f##*.kicad_pcb.}; [ -f work/snap/$t.kicad_pcb ] || cp "$f" work/snap/$t.kicad_pcb; done
ls work/snap | wc -l
