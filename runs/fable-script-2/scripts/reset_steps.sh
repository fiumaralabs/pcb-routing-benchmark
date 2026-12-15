#!/bin/sh
# usage: reset_steps.sh N  -- drop step snapshots/log lines after frame N
cd "$(dirname "$0")/.."
for f in tmp/steps/*.kicad_pcb; do n=$(basename $f .kicad_pcb); [ "$n" -gt "$1" ] && rm -f tmp/steps/$n.*; done
head -$1 frames/log.jsonl > tmp/log.head && cp tmp/log.head frames/log.jsonl
