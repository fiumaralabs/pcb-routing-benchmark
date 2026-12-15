import json,sys,math,itertools,os
parts={p['ref']:p for p in json.load(open('input-geometry.json'))}
for label in sys.argv[1:]:
 ps=json.load(open(f'attempts/{label}/placement.json'));boxes=[]
 for p in ps:
  r=p['componentId'];c=parts[r]['courtyard'];a=math.radians(p.get('ccwRotationDegrees',p['ccwRotationOffset']));cx=p['center']['x']+c['offsetFromCenter']['x']*math.cos(a)-c['offsetFromCenter']['y']*math.sin(a);cy=p['center']['y']+c['offsetFromCenter']['x']*math.sin(a)+c['offsetFromCenter']['y']*math.cos(a);w=abs(c['width']*math.cos(a))+abs(c['height']*math.sin(a));h=abs(c['width']*math.sin(a))+abs(c['height']*math.cos(a));boxes.append((r,cx-w/2,cy-h/2,cx+w/2,cy+h/2))
 overlaps=[]
 for a,b in itertools.combinations(boxes,2):
  dx=min(a[3],b[3])-max(a[1],b[1]);dy=min(a[4],b[4])-max(a[2],b[2]);
  if dx>1e-5 and dy>1e-5:overlaps.append((a[0],b[0],round(dx*dy,6)))
 outside=[b[0] for b in boxes if b[1]<-15.00002 or b[3]>15.00002 or b[2]<-14.00002 or b[4]>14.00002]
 if os.environ.get('KEEPIN_REPORT'):open(os.environ['KEEPIN_REPORT'],'w').write(json.dumps({'candidate':label,'automatically_placed_footprints':len(ps),'fixed_footprints':1,'courtyard_overlap_count':len(overlaps),'outside_keep_in':outside,'passed':not overlaps and not outside},indent=2))
 print(label,'placed',len(ps),'overlap_count',len(overlaps),'overlap_examples',overlaps[:5],'outside inner keep-in',outside)
