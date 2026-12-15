from recording import *
import routes as r
def maketrace(tr):
 n,l,w,p=tr
 if l=='v':
  v=k.PCB_VIA(b); v.SetViaType(k.VIATYPE_THROUGH);v.SetWidth(mm(w));v.SetDrill(mm(w/2));v.SetLayerPair(k.F_Cu,k.B_Cu)
  v.SetPosition(point(*p[0]));v.SetNet(nets[n])
  if n=='GND' and abs(p[0][0]-27.8)<2.30 and abs(p[0][1]-14.6)<2.30:
   v.SetFillingMode(k.FILLING_MODE_FILLED);v.SetCappingMode(k.CAPPING_MODE_CAPPED)
  b.Add(v)
 else:
  for s,t in zip(p,p[1:]):
   line=k.PCB_TRACK(b);line.SetLayer(layers[l]);line.SetWidth(mm(w));line.SetNet(nets[n]);line.SetStart(point(*s));line.SetEnd(point(*t));b.Add(line)
def build():
 drawoutline()
 for label,group in groups:
  for item in group:place(item)
 for label,lines in r.steps:
  for item in lines:maketrace(item)
 import artwork
 artwork.finish()
 json.dump(r.traces,open('scripts/data/traces.json','w'))
 if 'pour' in sys.argv:
  import copper
  copper.addall()
 save()
if __name__=='__main__':build()
