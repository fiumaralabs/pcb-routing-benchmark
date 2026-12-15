"""Re-emit the settled route in electrically meaningful groups and save its build sequence."""
from make import *
import artwork, copper
log = Path("frames/log.jsonl")
recorded = [json.loads(row) for row in log.read_text().splitlines()]
index = len(groups)
assert index == 35 and len(recorded) >= index
def frame(phase, step):
 global index
 index += 1
 if index <= len(recorded):
  assert recorded[index-1]['step'] == step
  return
 capture(phase, step, reconstructed=True)
drawoutline()
for label, group in groups:
 for item in group: place(item)
frame('place','Adjust bulk capacitor orientation and finish passive clearances')
artwork.finish()
frame('place','Add assembly references, pin numbers and port legends')
for label, lines in r.steps:
 assert lines, label
 for item in lines: maketrace(item)
 frame('route', label)
save('tmp/routing.kicad_pcb')
json.dump(r.traces,open('scripts/data/traces.json','w'))
copper.ruleareas()
for func, explanation in [
 (copper.vin,'Tie VIN castellations into modem reservoir bank'),
 (copper.powerout,'Join switcher output filter to 1V8'),
 (copper.top,'Fill coplanar ground and preserve the two isolated matching returns'),
 (copper.gnd3,'Ground fill around In3 signals'),
 (copper.gnd4,'Ground fill around In4 signals'),
 (copper.plane2,'Fill In2 host rail and west-side VIN corridor'),
 (copper.plane1,'Fill In1 reference beneath the RF feeds'),
 (copper.plane5,'Complete bottom ground reference, USB return and carrier lands')]:
 func()
 copper.fill()
 frame('pour',explanation)
print('Exported through frame',index,flush=True)
