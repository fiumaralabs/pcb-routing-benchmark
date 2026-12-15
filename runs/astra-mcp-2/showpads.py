from layout import *
import sys
for r in sys.argv[1:]:
 for key,(x,y,w,h,net,drill,sh) in pads.items():
  if key.split('.')[0]==r and (net!='GND' and not net.startswith('unconnected-') or len(raw[r]['pads'])<12):
   print(key,x,y,net)
