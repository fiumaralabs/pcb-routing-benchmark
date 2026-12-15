def dist(a,b):
 return max(a[0]-b[2],b[0]-a[2]),max(a[1]-b[3],b[1]-a[3])
def check():
 print('placed',len(P),'left:', sorted(set(raw).difference(P)))
 for a,b in itertools.combinations(rects,2):
  dx,dy=dist(rects[a],rects[b])
  if max(dx,dy)<-0.037:print('overlap',a,b,round(dx,4),round(dy,4),rects[a],rects[b])
 for r,b in rects.items():
  if min(b[0],b[1],33-b[2],31-b[3])<0.08:print('edge',r,b)
  for k,(x,y,w,h,net,drill,sh) in pads.items():
   if k.startswith('J20') and drill:
    gap=dist(b,(x-w/2,y-h/2,x+w/2,y+h/2))
    if max(gap)<.499:print('near edge pad',r,k,b,round(max(gap),3))
 json.dump(groups,open('logs/place.json','w'))
 json.dump(pads,open('logs/pads.json','w'))
if __name__=='__main__':check()
