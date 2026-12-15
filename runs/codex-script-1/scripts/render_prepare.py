from common import *
import shutil
b=p.LoadBoard(str(ROOT/'out/c1.kicad_pcb'))
folder=ROOT/'renders/all-fitted';folder.mkdir(parents=True,exist_ok=True)
shutil.copytree(ROOT/'out/models',folder/'models',dirs_exist_ok=True)
for f in b.GetFootprints():f.SetDNP(False)
save(b,'renders/all-fitted/c1.kicad_pcb')
for z in list(b.Zones()):b.Delete(z)
save(b,'renders/routes.kicad_pcb')
