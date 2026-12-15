#!/bin/zsh
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
cd /benchmark/runs/claudemax-script-2
typeset -A C
C[R]="/Modem interface/HOST_MODEM_RESET|U5.16|Q1.5"
C[S]="/Host and flash/FLASH_SCK|U5.17|U8.6"
C[G]="/GPIO5|U5.18|J20.12"
C[P]="/Modem interface/HOST_MODEM_POWERKEY|U5.15|Q1.2"
C[Q]="/Modem interface/HOST_MODEM_POWERKEY|R66.1|Q1.2"
for order in SRGPQ GSRPQ SGRPQ RGSPQ PSRGQ SPRGQ GPSRQ; do
  cur=route/rr0.kicad_pcb; ok=1; k=0
  for c in ${(s::)order}; do
    IFS='|' read net a bb <<< "${C[$c]}"
    k=$((k+1)); nxt=route/ord_${order}_$k.kicad_pcb
    if ACL=0.105 $KPY scripts/astar.py "$cur" "$net" "$a" "$bb" "$nxt" > /tmp/rt/ord.log 2>&1 && [ -f $nxt ]; then cur=$nxt; else ok=0; echo "$order fail at $c"; break; fi
  done
  if [ $ok = 1 ]; then echo "$order OK -> $cur"; cp $cur route/rr_ok.kicad_pcb; break; fi
done
