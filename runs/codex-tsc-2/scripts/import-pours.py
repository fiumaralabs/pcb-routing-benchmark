import pcbnew,json,sys
from pathlib import Path
b=pcbnew.LoadBoard(sys.argv[1]);data=json.load(open(sys.argv[2]));layers={'top':pcbnew.F_Cu,'inner1':pcbnew.In1_Cu,'inner2':pcbnew.In2_Cu,'inner3':pcbnew.In3_Cu,'inner4':pcbnew.In4_Cu,'bottom':pcbnew.B_Cu};nets={str(n.GetNetname()):n.GetNetCode() for n in b.GetNetsByNetcode().values()}
def pt(p):return pcbnew.VECTOR2I(pcbnew.FromMM(50+p['x']),pcbnew.FromMM(50-p['y']))
count=0
for pour in data:
 for shape in pour['shapes']:
  z=pcbnew.ZONE(b);z.SetLayer(layers[pour['layer']]);z.SetNetCode(nets[pour['net']]);z.SetLocalClearance(pcbnew.FromMM(.15));z.SetMinThickness(pcbnew.FromMM(.1));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL);z.SetZoneName('tscircuit '+pour['layer']+' GND');poly=z.Outline();poly.NewOutline()
  for p in shape['outer_ring']['vertices']:poly.Append(pt(p))
  for ring in shape['inner_rings']:
   h=poly.NewHole()
   for p in ring['vertices']:poly.Append(pt(p),-1,h)
  fill=pcbnew.SHAPE_POLY_SET(poly);fill.Fracture();z.SetFilledPolysList(layers[pour['layer']],fill);z.SetIsFilled(True);z.SetFillFlag(layers[pour['layer']],True);b.Add(z);count+=1
pcbnew.SaveBoard(sys.argv[3],b);Path(sys.argv[3]).with_suffix('.kicad_pro').write_bytes(Path('hardware/c1/c1.kicad_pro').read_bytes());print('Imported tscircuit pour polygons',count)
