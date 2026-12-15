import subprocess,pathlib
root=pathlib.Path('.').resolve();target=root/'renders';target.mkdir(exist_ok=True)
items=[('top','F.Cu,F.Silkscreen,F.Fab,Edge.Cuts'),('ground1','In1.Cu,Edge.Cuts'),('signal2','In2.Cu,Edge.Cuts'),('power3','In3.Cu,Edge.Cuts'),('ground4','In4.Cu,Edge.Cuts'),('bottom','B.Cu,Edge.Cuts')]
with open('logs/render-layers.log','w') as log:
 for name,layers in items:
  subprocess.run(['kicad-cli','pcb','export','svg','--layers',layers,'--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(target/(name+'.svg')),'out/c1.kicad_pcb'],stdout=log,stderr=log,check=True)
