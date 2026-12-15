from pathlib import Path
p=Path('checkpoints/route.dsn')
s=p.read_text();start=s.index('    (class kicad_default ');end=s.index('      (circuit',start)
s=s[:start]+s[start:end].replace(' GND ', ' ')+s[end:]
pos=s.index('    (class Power,Default')
s=s[:pos]+'    (class Ground GND (circuit (use_via "Via[0-5]_300:150_um")) (rule (width 200) (clearance 100)))\n'+s[pos:]
s=s.replace('(clearance 25 (type smd_smd))','(clearance 100 (type smd_smd))')
s=s.replace('(clearance 100)', '(clearance 130)')
Path('checkpoints/router-input.dsn').write_text(s)
