import pcbnew as p,math,json,re
import shutil
shutil.copyfile('checkpoints/prerouted.kicad_pcb','out/c1.kicad_pcb')
shutil.copyfile('hardware/c1/c1.kicad_pro','out/c1.kicad_pro')
b=p.LoadBoard('out/c1.kicad_pcb');fs={f.GetReference():f for f in b.GetFootprints()}
def v(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(q):return [p.ToMM(q.x),p.ToMM(q.y)]
moves={'C2':(2.8,10.4,90),'C3':(2.8,20.2,270),'C4':(3.8,13.4,180),'C5':(3.8,14.5,180),'C6':(3.8,15.6,180),'C7':(3.8,16.7,180),'R74':(3.8,6.1,0),
'U8':(15.8,26,0),'C9':(10.2,23.5,180),'C8':(5.6,28.2,180),'R21':(19.4,22,180),'R22':(17.4,22,180),'R23':(15.4,22,180),
'R30':(24.4,29.6,0),'C43':(20.15,24.1,90),'C34':(30.8,29.8,0),'C26':(23.6,14.0,90),'R31':(11.8,22.05,180),'C23':(11.1,29.125,0),'C24':(9.5,29.125,0),'C25':(7.9,29.125,0),
'Y1':(24.8,17.2,90),'C33':(24.6,19.2,0)}
for r,(x,y,a) in moves.items():
 f=fs[r];old={q.GetNumber():q.GetPosition() for q in f.Pads() if q.GetNumber()};f.SetPosition(v(x,y));f.SetOrientationDegrees(a)
 for q in f.Pads():
  if q.GetNumber() not in old:continue
  for t in b.GetTracks():
   if isinstance(t,p.PCB_VIA) and t.GetNetCode()==q.GetNetCode() and (t.GetPosition()-old[q.GetNumber()]).EuclideanNorm()<2000:t.SetPosition(q.GetPosition())
# Fix retained connector keepout via and ensure all vias meet 0.2 mm hole-to-copper with 0.1 mm copper clearance.
for t in list(b.GetTracks()):
 if isinstance(t,p.PCB_VIA):
  if math.hypot(p.ToMM(t.GetPosition().x)-2.5,p.ToMM(t.GetPosition().y)-1.025)<.01:b.Delete(t);continue
  if t.GetWidth()==p.FromMM(.3):t.SetWidth(p.FromMM(.35))
boxes={}
for r,f in fs.items():
 if r=='J20':continue
 box=f.GetBoundingBox(False,False);boxes[r]=[p.ToMM(z) for z in [box.GetLeft(),box.GetTop(),box.GetRight(),box.GetBottom()]]
for r,bb in boxes.items():
 for s,cc in boxes.items():
  if r<s and not(bb[2]<=cc[0] or bb[0]>=cc[2] or bb[3]<=cc[1] or bb[1]>=cc[3]):print('OVERLAP',r,s,bb,cc)
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);p.SaveBoard('checkpoints/refined-prerouted.kicad_pcb',b)
p.ExportSpecctraDSN(b,'out/refined.dsn')
s=open('out/refined.dsn').read().replace('Via[0-5]_300:150_um','Via[0-5]_350:150_um')
# All 0.3/0.15 default via padstack circles become 0.35/0.15. Drills remain 0.15.
s=re.sub(r'(\(circle (?:F.Cu|In[1-4].Cu|B.Cu)) 300\)',r'\1 350)',s)
settings='''(autoroute_settings
 (autoroute on) (postroute on) (vias on)
 (layer_rule F.Cu (active on) (preferred_direction horizontal))
 (layer_rule In1.Cu (active off) (preferred_direction horizontal))
 (layer_rule In2.Cu (active on) (preferred_direction vertical))
 (layer_rule In3.Cu (active on) (preferred_direction horizontal))
 (layer_rule In4.Cu (active on) (preferred_direction vertical))
 (layer_rule B.Cu (active off) (preferred_direction horizontal))
 )'''
s=s.replace('(boundary',settings+'\n(boundary',1)
open('out/refined.dsn','w').write(s)
json.dump({r:[*xy(f.GetPosition()),f.GetOrientationDegrees()] for r,f in fs.items()},open('placement.json','w'),indent=2)
