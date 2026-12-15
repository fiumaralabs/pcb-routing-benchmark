import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb')
for f in b.GetFootprints():
 f.Value().SetVisible(False)
 if f.GetReference()=='J20':continue
 t=f.Reference();t.SetLayer(p.F_Fab);t.SetVisible(True);t.SetPosition(f.GetPosition());t.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T));t.SetTextSize(p.VECTOR2I(p.FromMM(.5),p.FromMM(.5)));t.SetTextThickness(p.FromMM(.08))
for text,x,y,size in [('SOM-C1',10.5,1.7,.6),('LTE',2.5,5.3,.55),('GNSS',28.0,.65,.55),('BLE',30.5,13.1,.55),('1V8',1.8,27.6,.6)]:
 t=p.PCB_TEXT(b);t.SetText(text);t.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)));t.SetLayer(p.F_SilkS);t.SetTextSize(p.VECTOR2I(p.FromMM(size),p.FromMM(size)));t.SetTextThickness(p.FromMM(.1));b.Add(t)
p.SaveBoard('out/c1.kicad_pcb',b)
