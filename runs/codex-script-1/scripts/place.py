from common import *
b=p.LoadBoard(str(ROOT/'hardware/c1/c1.kicad_pcb'))
fps={f.GetReference():f for f in b.GetFootprints()}
# Coordinates are millimetres, with the origin at the upper-left outline corner.
groups=[
 {'J20':(16.5,15.5,0)},
 {'U3':(10.8,11.9,90),'J1':(3.7,23.5,180)},
 {'U5':(25.5,18.4,90),'U8':(26.8,26.0,270)},
 {'U10':(27.8,4.2,0),'J10':(28.9,9.3,180),'J2':(23.7,9.3,0)},
 {'C2':(11.9,24.8,90),'C3':(14.5,24.8,90),'C4':(12.9,22.05,90),'C5':(14.05,22.05,90),'C6':(15.2,22.05,90),'C7':(16.35,22.05,90)},
 {'U1':(3.3,28.1,0),'C8':(1.7,27.5,90),'C1':(4.3,26.6,180),'L1':(7.5,27.0,0),'C9':(10.2,28.4,90)},
 {'C22':(3.0,5.5,90),'R74':(8.6,22.0,90),'R75':(9.7,22.0,90)},
 {'R21':(19.0,5.3,0),'R22':(19.0,6.45,0),'R23':(19.0,7.6,0),'C23':(20.7,5.3,90),'C24':(20.7,6.9,90),'C25':(20.7,8.5,90),'C26':(19.5,3.0,0),'R27':(11.0,29.3,0)},
 {'R24':(9.2,1.8,90),'R25':(10.4,1.8,90),'R26':(11.6,1.8,90),'C27':(13.0,1.8,90),'C28':(14.1,1.8,90),'C29':(15.2,1.8,90)},
 {'L4':(25.3,14.1,90),'L5':(25.3,12.5,90),'L6':(23.7,11.7,90),'C40':(26.5,13.3,0),'C41':(26.5,11.7,0),'C42':(22.5,10.9,180),'Y1':(22.8,13.2,270),'C37':(24.0,15.3,0)},
 {'L3':(20.8,16.5,90),'FB2':(20.8,18.7,90),'C35':(21.3,17.9,180),'C36':(21.2,20.4,180),'C39':(20.5,19.5,180),'C34':(22.7,16.0,90),'C33':(21.0,21.7,180),'C32':(29.3,19.8,90),'C31':(26.9,22.6,90),'C30':(17.2,25.0,90)},
 {'Y2':(22.5,24.0,90),'C44':(26.2,15.1,90),'R33':(27.4,14.1,90),'C45':(28.5,14.1,90),'R34':(29.8,14.1,90)},
 {'R68':(20.5,10.0,0),'R69':(20.5,10.9,0),'R70':(20.5,11.8,0),'R71':(20.5,12.7,0),'R72':(20.5,13.6,0),'R73':(20.5,14.5,0),'Q1':(19.1,23.0,90),'R66':(19.3,24.7,0),'R67':(19.3,25.8,0)},
 {'C43':(24.5,29.4,180),'R30':(29.6,21.4,0),'R31':(30.6,26.0,90),'R32':(24.5,21.7,90)},
 {'C80':(23.9,3.0,180),'C81':(27.3,7.0,90),'R80':(29.9,6.9,0),'R81':(31.3,4.7,270)},
 {'R90':(30.0,16.8,90),'R91':(30.0,19.2,90)}
]
for f in fps.values():
 f.Reference().SetVisible(False);f.Value().SetVisible(False)
 for g in f.GraphicalItems():
  if hasattr(g,'GetText') and g.GetText()=='${REFERENCE}': g.SetVisible(False)
# Mark castellations explicitly while preserving all pad sizes, numbers and nets.
for pad in fps['J20'].Pads():
 if pad.GetAttribute()==p.PAD_ATTRIB_PTH: pad.SetProperty(p.PAD_PROP_CASTELLATED)
for a,c in [((0,0),(33,0)),((33,0),(33,31)),((33,31),(0,31)),((0,31),(0,0))]:
 s=p.PCB_SHAPE(b);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(v(*a));s.SetEnd(v(*c));s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));b.Add(s)
placed=0
for i,group in enumerate(groups):
 for ref,(x,y,ang) in group.items():
  f=fps[ref];f.SetOrientationDegrees(ang);f.SetPosition(v(x,y));placed+=1
 frame(b,'place',f'group {i+1}: '+', '.join(group),placed)
assert placed==78,(placed,set(fps)-set(k for g in groups for k in g))
assert all(not f.IsFlipped() for f in fps.values())
save(b,'checkpoints/placed.kicad_pcb')
print('Placed',placed)
