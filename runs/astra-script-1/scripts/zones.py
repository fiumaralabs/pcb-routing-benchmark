import pcbnew as k,json
b=k.LoadBoard('out/c1.kicad_pcb')
def tup(pt):return [round(pt.x/1e6-100,6),round(pt.y/1e6-80,6)]
out=[]
for z in b.Zones():
 if z.GetIsRuleArea():continue
 l=z.GetLayer()
 pp=z.GetFilledPolysList(l)
 for i in range(pp.OutlineCount()):
  p=pp.COutline(i)
  out.append([z.GetNetname(),b.GetLayerName(l),[tup(p.CPoint(j)) for j in range(p.PointCount())]])
json.dump(out,open('tmp/poly.json','w'))
