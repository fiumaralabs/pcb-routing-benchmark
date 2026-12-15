from xml.etree import ElementTree as E
from collections import Counter
import re
r=E.parse('frames/0260.svg').getroot()
for j,part in enumerate(r):
 if part.tag.endswith('g'):
  print(j,part.get('style','').split(';')[0],','.join(re.findall(r'(?:stroke|fill):#(\w+)',part.get('style',''))), re.findall(r'stroke-width:([^;]+)',part.get('style','')),len(part),dict(Counter(ch.tag.split('}')[-1] for ch in part)), len(E.tostring(part)),str(part[0].attrib if len(part) else '')[:90])
