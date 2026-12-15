import pcbnew as p
from pathlib import Path
b=p.LoadBoard('out/c1.kicad_pcb')
for f in b.GetFootprints():f.SetDNP(False)
p.SaveBoard('render/c1-preview.kicad_pcb',b)
q=Path('render/models')
if not q.exists():q.symlink_to('../out/models',target_is_directory=True)
