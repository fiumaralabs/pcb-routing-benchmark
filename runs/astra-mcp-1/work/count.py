#!/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
import pcbnew
b=pcbnew.LoadBoard('out/c1.kicad_pcb')
print(b.GetConnectivity().GetUnconnectedCount(False),sum(isinstance(t,pcbnew.PCB_VIA) for t in b.GetTracks()))
