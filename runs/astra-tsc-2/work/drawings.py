"""Presentation of the KiCad SVG. Only the plotted colours, opacity and layer order change."""
from pathlib import Path
import xml.etree.ElementTree as ET
import copy,subprocess,re,json,html
from export import read
ET.register_namespace('','http://www.w3.org/2000/svg')
source=ET.parse('frames/0352.svg').getroot()
d=read('solution.json')
p=read('pins.json')
palette=['#FF7268','#78C990','#FFB64E','#33DAC9','#EF83CC','#639FFF']
colors=['#C83434','#7FC87F','#CE7D2C','#4FCBCB','#DB628B','#4D7FC4']
names=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
bg='#0C1824'
land='#EBD292'
via='#FFE8AD'
ink='#F6F7F9'
mask='#081423'
def decorate(g,opacity=1,force=None):
    text=ET.tostring(g,encoding='unicode')
    for col,rep in zip(colors,palette):text=text.replace(col,force or rep)
    text=text.replace('#AFAFAF',force or '#CAD4DD').replace('#F2EDA1',force or '#FFFFFF').replace('#D0D2CD',force or '#B6D7E4').replace('#FFFFFF',force or ink)
    return '<g opacity="'+str(opacity)+'">'+text+'</g>'
def title(x,y,st,h,color,anchor='start',weight=500,extra=''):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-family="Helvetica" font-size="{h}" fill="{color}" {extra}>{html.escape(st)}</text>'
def box(x,y,w,h,fill,attr=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {attr}/>'
def path(x,y,x1,y1,color,th=.05):
    return f'<path d="M{x},{y} L{x1},{y1}" stroke="{color}" stroke-width="{th}" stroke-linecap="round"/>'
def save(s,name):
    src=Path(name+'.svg')
    src.write_text(s+'</svg>')
    subprocess.run(['node','raster.mjs',str(src),name+'.png','3300',bg],check=True)
    subprocess.run(['node','raster.mjs',str(src),'tmp/'+name+'.png','1180',bg],check=True)
holes=[];pads=[];silk=[];fab=[];edge=[];vlist=[]
fills=[[] for _ in names];wires=[[] for _ in names]
for i,g in enumerate(source):
    if i<2 or not len(g):continue
    style=g.get('style','')
    if '#FFFFFF' in style:holes.append(decorate(g,1,mask));continue
    if '#AFAFAF' in style:fab.append(decorate(g,.48));continue
    if '#F2EDA1' in style:silk.append(decorate(g,.96));continue
    if '#D0D2CD' in style:edge.append(decorate(g));continue
    lid=next((k for k,col in enumerate(colors) if col in style),0)
    if i==2 or i==3 or 'stroke-width:1.0000' in style:
        if lid==0:pads.append(decorate(g,1,land))
        elif lid==5:
            h=copy.deepcopy(g)
            for q in list(h):
                if not q.get('style'):h.remove(q)
            if len(h):pads.append(decorate(h,.65,'#82AAE5'))
        continue
    h=copy.deepcopy(g)
    for q in list(h):
        if q.get('style','').startswith('fill:#') and q.tag.endswith('path'):
            fills[lid].append(decorate(q,[.09,.042,.037,.039,.037,.043][lid]))
            h.remove(q)
    if 'fill:none;' in style:
        if len(h):wires[lid].append(decorate(h,[1,.9,.95,.94,.9,.94][lid]))
    elif lid==0:vlist.append(decorate(h,1,via))
assert sum(len(k) for k in fills)>10
assert len(edge)==1 and len(vlist)==1
print('zone shapes',[len(f) for f in fills])
def head(height,bgcol):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="3300" height="{int(height*3300/34.6)}" viewBox="-.8 -.8 34.6 {height}">'+box(-.8,-.8,34.6,height,bgcol)
def boardOpen(color):
    return '<defs><clipPath id="board"><rect width="33" height="31"/></clipPath></defs><g clip-path="url(#board)">'+box(0,0,33,31,color)
def footer(caption):
    return path(0,31.64,33,31.64,'#3A4B5C',.027)+title(0,32.62,caption,.53,'#EBF2F9','start',700)
def combined():
    s=head(34.15,bg)+boardOpen('#0C1928')
    for k in [1,2,3,4,5,0]:s+=''.join(fills[k])
    for k in [4,3,2,1,5,0]:s+=''.join(wires[k])
    s+=''.join(pads+vlist+fab+silk+holes)+'</g>'+''.join(edge)
    s+=footer('SOM-C1')
    for i,n in enumerate(names):
        x=4.1+i*3.48
        s+=path(x,32.45,x+.57,32.45,palette[i],.13)
        s+=title(x+.87,32.60,n,.45,'#E7EFF7')
    s+=title(33,32.62,'33 × 31 mm  /  Top view',.46,'#C9D8E4','end')
    save(s,'combined')
def assembly():
    s=head(34.15,bg)+boardOpen('#183645')
    s+=''.join(pads+holes)
    # The assembly key uses a single set of reference labels.
    pad1={}
    for c in d['prefix']:
        ref=c['componentId']
        m=p[ref]
        x=16.5+c['center']['x']
        y=15.5-c['center']['y']
        rot=c['ccwRotationOffset']%360
        def rotXY(ox,oy):
            return {0:(ox,-oy),90:(-oy,-ox),180:(-ox,oy),270:(oy,ox)}[rot]
        if ref=='J20':
            for q in m['pads']:
                if not q['drill']:continue
                xx=x+q['x'];yy=y-q['y']
                if abs(q['x'])==16.5:xx+=1.36 if xx<1 else -1.36
                else:yy+=1.35 if yy<1 else -1.35
                s+=title(xx,yy+.096,q['number'],.267,'#A9CBD8','middle',500)
            continue
        x1,y1,x2,y2=m['court']
        ox,oy=rotXY((x1+x2)/2,(y1+y2)/2)
        w,h=map(abs,rotXY(x2-x1,y2-y1))
        xx=x+ox;yy=y+oy
        unused=m['dnp']
        big=ref[0] in 'UJL' and w>2
        fill=('#102C41' if big else '#27485B') if not unused else '#183B46'
        color='#68D8C6' if unused else '#F0F6FF'
        stroke='#7DDCCB' if unused else '#9AB2C5'
        ext='stroke-dasharray=".16 .085"' if unused else ''
        s+='<g><title>'+html.escape(ref+'  '+m['value']+(' (DNP)' if unused else ''))+'</title>'
        s+=box(xx-w/2+.065,yy-h/2+.065,w-.13,h-.13,fill,f'stroke="{stroke}" stroke-width=".025" rx=".055" {ext} fill-opacity=".92"')
        vertical=h/w>1.5
        a,b=(h,w) if vertical else (w,h)
        fs=min(.68,(a-.21)/(len(ref)*.68),.55*(b-.15))
        s+=title(xx,yy+fs*.35,ref,fs,color,'middle',700,f'transform="rotate({-90 if vertical else 0} {xx} {yy})"')
        if big:
            first=next((g for g in m['pads'] if g['number'] in ('1','A1')),None)
            if first:
                fx,fy=rotXY(first['x'],first['y'])
                s+=f'<circle cx="{x+fx}" cy="{y+fy}" r=".083" fill="#F4CD75"/>'
        s+='</g>'
    s+='</g>'+''.join(edge)+footer('SOM-C1   /   Top assembly')
    s+=title(12.45,32.62,'J20 along all four edges',.46,'#C9D8E4')
    s+=title(33,32.62,'Dashed outline = DNP',.46,'#78DDC9','end')
    save(s,'assembly')
combined()
assembly()
