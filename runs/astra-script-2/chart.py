from layout import *
from PIL import Image,ImageDraw,ImageFont
import sys
S=40
im=Image.new("RGB",(33*S+2,31*S+2),'#141821')
d=ImageDraw.Draw(im)
font=ImageFont.load_default(size=16)
def rect(box,**kw):
    d.rectangle(tuple(round(i*S) for i in box),**kw)
for x in range(34):
    d.line((x*S,0,x*S,31*S),fill='#373a44')
    d.text((x*S,6),str(x),fill='grey',font=font)
for y in range(32):
    d.line((0,y*S,33*S,y*S),fill='#373a44')
    d.text((0,y*S),str(y),fill='grey',font=font)
for r,b in bounds.items():
    rect(b,outline='#68959e',fill=('#102e38' if r[0] in 'UQ' else '#302940' if r[0] in 'LYJ' else '#2d3438'))
for p,(x,y,n,w,h,z,sh) in pads.items():
    rect((x-w/2,y-h/2,x+w/2,y+h/2),outline='#000000',fill={'GND':'#547587','VIN':'#eb4a3e','VDD_HOST_1V8':'#e37e40'}.get(n,'#b1577b' if 'ANT' in n or 'RF' in n or n=='BLE_UFL' else '#454549' if n.startswith('unconnected') else '#ba9b57'))
if len(sys.argv)>1:
    rt=json.load(open(sys.argv[1]))
    for z,col in [(3,'#e796ff'),(2,'#83ffa1'),(5,'#30affe'),(0,'#ff4242')]:
        for step in rt:
            for n,l,w,ps in step['items']:
                if l==z:
                    d.line([(round(x*S),round(y*S)) for x,y in ps],fill=col,width=round(w*S))
    for step in rt:
        for n,l,w,ps in step['items']:
            if l<0:
                x,y=ps[0]; a=S*w/2
                d.ellipse((S*x-a,S*y-a,S*x+a,S*y+a),fill='black',outline='white' if n=='GND' else 'orange',width=2)
for r,b in bounds.items():
    x,y,a=place[r]
    d.text((x*S,y*S),r,anchor='mm',font=font,fill='white',stroke_width=1,stroke_fill='#181824')
im.save("work/chart.png")
