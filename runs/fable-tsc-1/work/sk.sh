#!/bin/zsh
# sk.sh sw/v056 0.1 — re-pack a sweep config with extra keep-in margin -> sk/sw_v056.*, then pm + courtyard check
cd ${0:a:h}
o=sk/${1//\//_}
cfg=$(bun -e "const m=JSON.parse(require('fs').readFileSync('$1.meta.json','utf8')).cfg; console.log(JSON.stringify({...m, route:false, out:'$o', keepin:$2}))")
bun gen.mjs "$cfg" > $o.log 2>&1
if grep -q error $o.log; then echo "$o PACKFAIL"; else bun pm.mjs $o.json >> sk/pm.jsonl; ./keepin.sh $o; fi
