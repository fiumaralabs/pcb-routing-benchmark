import cairosvg,io,pathlib
from PIL import Image,ImageDraw,ImageFont
items=[('top','F.Cu · components and RF'),('ground1','In1.Cu · ground reference'),('signal2','In2.Cu · signals'),('power3','In3.Cu · host power and signals'),('ground4','In4.Cu · ground reference'),('bottom','B.Cu · signals and ground')]
W,H=3000,2160;canvas=Image.new('RGB',(W,H),'#eef1f4');d=ImageDraw.Draw(canvas)
fontpath='/System/Library/Fonts/Supplemental/Arial.ttf'
font=ImageFont.truetype(fontpath,28);big=ImageFont.truetype(fontpath,42);small=ImageFont.truetype(fontpath,23)
d.text((40,24),'SOM-C1  |  33 × 31 mm  |  Six-layer routing review',font=big,fill='#172b42')
d.text((40,83),'All layers viewed from top. 78 top-side footprints. Original J20 geometry and project rules retained.',font=small,fill='#4c6176')
for i,(stem,title) in enumerate(items):
 x=20+(i%3)*995;y=142+(i//3)*995
 d.rounded_rectangle((x,y,x+970,y+970),radius=12,fill='white',outline='#cad2dc',width=2)
 d.text((x+22,y+17),title,font=font,fill='#172b42')
 raw=cairosvg.svg2png(url=str(pathlib.Path('renders')/(stem+'.svg')),output_width=910,background_color='white')
 im=Image.open(io.BytesIO(raw)).convert('RGB');canvas.paste(im,(x+30,y+70))
 im.save(pathlib.Path('renders')/(stem+'.png'))
canvas.save('combined.png')
