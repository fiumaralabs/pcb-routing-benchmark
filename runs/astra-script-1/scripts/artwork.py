from board import *
def lettering(text,x,y,h=.55,w=.46,stroke=.094,theta=0,l=k.F_SilkS):
 txt=k.PCB_TEXT(b);txt.SetLayer(l);txt.SetText(text)
 txt.SetTextSize(size(w,h));txt.SetTextThickness(mm(stroke));txt.SetTextAngle(angle(theta))
 txt.SetPosition(point(x,y));b.Add(txt)
def line(w,*pts,l=k.F_SilkS):
 for s,t in zip(pts,pts[1:]):
  p=k.PCB_SHAPE(b);p.SetShape(k.SHAPE_T_SEGMENT);p.SetLayer(l);p.SetStart(point(*s));p.SetEnd(point(*t));p.SetWidth(mm(w));b.Add(p)
def labels():
 # Upper left identification block
 lettering('SOM',2.30,1.08,.64,.65,.115)
 line(.26,(2.43,2.14),(1.49,2.14),(1.06,2.57),(1.06,3.54),(1.49,3.97),(2.43,3.97))
 line(.26,(2.98,2.58),(3.42,2.14),(3.42,3.97))
 line(.255,(2.97,3.97),(3.85,3.97))
 # Coax ports
 lettering('J1 LTE',5.37,1.02,.60,.46,.107)
 lettering('J2 BLE',27.63,1.02,.60,.46,.107)
 lettering('J10 GNSS',13.79,27.28,.53,.44,.091,90)
 # Carrier numbering
 for text,x,y in [('1',1.22,5.48),('14',.90,24.84),('15',5.04,30.38),('28',23.99,30.38),('29',32.10,24.84),('42',32.10,6.12),('43',25.77,.68),('56',7.23,.68)]:
  lettering(text,x,y,.53,.405,.094)
 # Interface legends
 lettering('SIM2',9.83,3.67,.56,.47,.105,90)
 lettering('SIM1',11.91,29.28,.53,.46,.10)
 lettering('USB',19.675,2.42,.58,.52,.11)
 line(.115,(18.28,1.35),(18.28,1.62),(21.07,1.62),(21.07,1.35))
 lettering('RST',31.10,7.23,.50,.40,.09)
 lettering('1V8',4.72,29.28,.52,.49,.09)
 # Corner ticks around large packages
 line(.14,(3.94,7.47),(3.94,6.27),(5.10,6.27))
 line(.14,(20.89,6.27),(22.06,6.27),(22.06,7.47))
 line(.14,(3.94,21.08),(3.94,22.45),(5.10,22.45))
 line(.14,(20.87,22.45),(22.06,22.45),(22.06,21.15))
 lettering('U3',2.86,6.52,.55,.49,.098)
 lettering('U8',28.03,29.98,.54,.46,.093)
 lettering('U10',20.49,29.08,.52,.44,.092)
 lettering('U1',4.74,25.39,.50,.44,.09)
 lettering('U5',28.34,19.18,.52,.45,.092,90)
 lettering('Y1',22.41,8.52,.50,.42,.09,90)

def enable_models():
 for ref in ['J1','J2','J10','Y1','Y2']:
  for model in [F[ref].Models()[0]]:
   if ref.startswith('J'):
    model.m_Filename='${KICAD10_3DMODEL_DIR}/Connector_Coaxial.3dshapes/U.FL_Hirose_U.FL-R-SMT-1_Vertical.step'
    model.m_Rotation.z=-90
   elif ref=='Y1':
    model.m_Filename='${KICAD10_3DMODEL_DIR}/Crystal.3dshapes/Crystal_SMD_2016-4Pin_2.0x1.6mm.step'
    model.m_Rotation.z=180
   else:model.m_Filename='${KICAD10_3DMODEL_DIR}/Crystal.3dshapes/Crystal_SMD_3215-2Pin_3.2x1.5mm.step'
def fabrication():
 for ref,(x,y,a) in loc.items():
  if ref=='J20':continue
  big=ref in ['U3','U5','U8','U10','J1','J2','J10','L1']
  tiny=F[ref].GetFPIDAsString().find('0201')!=-1
  h,w,s=(.68,.56,.1) if big else ((.21,.16,.031) if tiny else (.34,.265,.051))
  if ref in ['Y1','Y2','U1','L3','C8','C9','C30']: h,w,s=.46,.37,.075
  if ref in ['C2','C3']: h,w,s=.6,.5,.085
  if ref=='U3': h,w,s=1.30,1.10,.19
  showref(ref,x,y,0 if big else a,h,w,k.F_Fab)
  F[ref].Reference().SetTextThickness(mm(s))
def finish():
 fabrication()
 labels()
 enable_models()
