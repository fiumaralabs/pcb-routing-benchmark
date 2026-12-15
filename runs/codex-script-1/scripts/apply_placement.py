from common import *
b=p.LoadBoard(str(ROOT/'checkpoints/placed.kicad_pcb'))
fps={f.GetReference():f for f in b.GetFootprints()}
for i,(ref,(x,y,a)) in enumerate(json.load(open('placement.json')).items()):
 f=fps[ref];f.SetOrientationDegrees(a);f.SetPosition(v(x,y));f.Reference().SetVisible(True);f.Reference().SetLayer(p.F_Fab);f.Reference().SetPosition(v(x,y));f.Reference().SetTextSize(v(.55,.55));f.Reference().SetTextThickness(p.FromMM(.08));f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
 if i%5==4:frame(b,'place',f'Clearance refinement through {ref}')
frame(b,'place','Courtyard packing complete')
save(b,'checkpoints/packed.kicad_pcb')
print('saved')
