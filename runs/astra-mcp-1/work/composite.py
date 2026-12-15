"""Restyle the exact single-file KiCad CLI export for simultaneous layer review."""
import re,sys,copy
from pathlib import Path
from xml.etree import ElementTree as E
sys.path.insert(0,'work/tmp/deps')
import cairosvg
ns="http://www.w3.org/2000/svg"
E.register_namespace('',ns)
def tag(name):return '{'+ns+'}'+name
ref=E.parse(sorted(Path('frames').glob('*.svg'))[-1]).getroot()
assert len(ref)==219 and len(ref[5])==183 and len(ref[160])==178
doc=E.Element(tag('svg'),width='3480',height='3420',viewBox='-0.9 -0.9 34.8 34.2')
def add(o,kind,**props):return E.SubElement(o,tag(kind),{k.replace('_','-'):str(v) for k,v in props.items()})
bg='#0b131e'
add(doc,'rect',x=-1,y=-1,width=36,height=36,fill=bg)
add(doc,'rect',x=0,y=0,width=33,height=31,fill='#101b29')
clip=add(add(doc,'defs'),'clipPath',id='edge')
add(clip,'rect',x=0,y=0,width=33,height=31)
g=add(doc,'g',clip_path='url(#edge)',stroke_linejoin='round',stroke_linecap='round')
def style(o,colour=None,opacity=1,replace=None):
 new=copy.deepcopy(o)
 if opacity!=1:new.set('opacity',str(opacity))
 for z in new.iter():
  if 'style' in z.attrib:
   val=z.get('style')
   if colour:val=re.sub('#[a-fA-F0-9]{6}',colour,val)
   if replace:val=replace(val)
   z.set('style',val)
 return new
def stroke(t):return t.get('style','').startswith('fill:#')
def paths(ind,colour,opacity=1,test=lambda p:True,replace=None):
 for j in ind:
  p=style(ref[j],colour,opacity,replace)
  p[:]=[ch for ch in p if test(ch)]
  if len(p):g.append(p)
# All zone polygons are retained, with restrained opacity. Do not mask traces with foreground pours.
for i,color,opacity in [(135,'#408a71',.055),(126,'#45916f',.07),(128,'#c68b4b',.085),(151,'#607cd1',.12)]:
 paths([i],color,opacity,lambda p:p.tag==tag('path') and stroke(p))
fpolys=[p for p in ref[124] if stroke(p)]
for j,p in enumerate(fpolys):
 g.append(style(p,'#f28a52' if j in [0,1,len(fpolys)-1] else '#638097',.27 if j in [0,1,len(fpolys)-1] else .15))
paths(range(136,143),'#527ac4',.36,stroke)
paths([2,3],'#de7259',.80)
paths([4],'#de7259',.80,stroke)
paths([4],'#f4c36c',.97,lambda p:not stroke(p))
paths(range(144,152),'#69a0ff',.91,lambda p:not stroke(p))
paths(range(131,134),'#55e4d3',.91)
paths(range(6,125),'#ff8366',.96,lambda p:not stroke(p))
paths([5],'#f8d999',.98)
paths([160,161],'#e1e9f4',.58,lambda p:p.tag in (tag('path'),tag('circle')),lambda x:re.sub('stroke-width:[.0-9]+','stroke-width:0.038',x))
paths(range(152,159),'#fff4cb',1)
paths([159],'#d2dee9',.92,replace=lambda x:re.sub('stroke-width:[.0-9]+','stroke-width:0.045',x))
paths(range(162,219),bg)
# Stroked KiCad fabrication references with a keyline for legibility.
for width,col in [(.14,'#101722'),(.069,'#f6fbff')]:
 paths([160],col,1,lambda p:p.tag==tag('g'),lambda x:re.sub('stroke-width:[.0-9]+','stroke-width:'+str(width),x))
for x,name,col in [(0,'F.Cu','#ff8366'),(5.42,'In3.Cu','#55e4d3'),(11.02,'B.Cu','#69a0ff'),(16.48,'Vias','#f8d999'),(21.28,'F.SilkS','#fff4cb'),(27.84,'F.Fab','#f6fbff')]:
 add(doc,'line',x1=x+.17,x2=x+1.23,y1=32.20,y2=32.20,stroke=col,stroke_width=.20,stroke_linecap='round')
 add(doc,'text',x=x+1.65,y=32.44,fill='#cfdae4',font_family='Menlo',font_size='.68').text=name
raw=E.tostring(doc)
Path('combined.svg').write_bytes(raw)
cairosvg.svg2png(bytestring=raw,write_to='combined.png',output_width=3480)
