import pcbnew as p
print('VIA', [x for x in dir(p.PCB_VIA) if 'Tent' in x or 'Mask' in x])
print('ZONE', [x for x in dir(p.ZONE) if 'Island' in x or 'Priority' in x or 'Name' in x])
print('FP', [x for x in dir(p.FOOTPRINT) if 'DNP' in x])
print('ENUM', [x for x in dir(p) if 'ISLAND_REMOVAL' in x])
