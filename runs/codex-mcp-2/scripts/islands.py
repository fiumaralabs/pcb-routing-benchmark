import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb');b.BuildConnectivity()
z=next(z for z in b.Zones() if z.GetLayer()==p.F_Cu)
print(z.IsIsland.__doc__)
for i in range(z.GetFilledPolysList(p.F_Cu).OutlineCount()):
 print(i,z.IsIsland(p.F_Cu,i))
