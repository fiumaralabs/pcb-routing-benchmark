import pcbnew
b=pcbnew.LoadBoard('out/c1.kicad_pcb');p=next(iter(next(f for f in b.GetFootprints() if f.GetReference()=='L1').Pads()))
print(p.GetEffectivePolygon.__doc__)
print(p.GetCustomShapeAsPolygon.__doc__)
print('island mode',[(b.GetLayerName(z.GetLayer()),z.GetIslandRemovalMode(),z.GetMinIslandArea()) for z in b.Zones()])
