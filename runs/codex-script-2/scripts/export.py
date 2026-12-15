import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb')
print(p.ExportSpecctraDSN(b,'out/c1.dsn'))
