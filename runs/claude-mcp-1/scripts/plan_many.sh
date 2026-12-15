#!/bin/zsh
# plan_many.sh out.json "NET|A|B[|startL|goalL]" ...  -> sequential plans, each sees previous as obstacles
cd "${0:A:h}/.."
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
out=$1; shift; echo "[]" > $out
for job in "$@"; do
  IFS='|' read -r net a b sl gl nv <<< "$job"
  r=$(NOVIA=$nv EXTRA=$out $PY scripts/gridroute.py "$net" "$a" "$b" F.Cu,In2.Cu,In4.Cu,B.Cu ${sl:--} ${gl:--} 2>/dev/null | tail -1)
  if [[ $r == \{* ]]; then python3 -c "import json,sys;l=json.load(open('$out'));l.append(json.loads(sys.argv[1]));json.dump(l,open('$out','w'))" "$r"; echo "OK $net $(python3 -c "import json,sys;d=json.loads(sys.argv[1]);print(len(d['segments']),'segs',len(d['vias']),'vias')" "$r")"; else echo "FAIL $net: $r"; fi
done
