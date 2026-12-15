import pcbnew as p
b=p.LoadBoard('hardware/c1/c1.kicad_pcb')
f=next(f for f in b.GetFootprints() if f.GetReference()=='L1');d=next(iter(f.Pads()))
print('pad bbox',d.GetBoundingBox().Format())
print('poly methods',[s for s in dir(d) if any(w in s for w in ['Poly','Shape','Primitive'])])
f=next(f for f in b.GetFootprints() if f.GetReference()=='J1')
print('zone methods',[s for s in dir(f) if 'Zone' in s]);z=next(iter(f.Zones()));print('zone polys',[s for s in dir(z) if any(w in s for w in ['Poly','Outline','Corner','Keepout'])]);o=z.Outline();print('poly methods',[s for s in dir(o) if any(w in s for w in ['COutline','Vertex','Point','Outline'])]);print('points',[o.CVertex(i).Format() for i in range(o.TotalVertices())])
