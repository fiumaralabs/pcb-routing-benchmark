import pcbnew as p,re,sys
b=p.LoadBoard('out/c1.kicad_pcb');filename=sys.argv[1] if len(sys.argv)>1 else 'out/planes.dsn';p.ExportSpecctraDSN(b,filename)
s=open(filename).read().replace('Via[0-5]_300:150_um','Via[0-5]_350:150_um');s=re.sub(r'(\(circle (?:F.Cu|In[1-4].Cu|B.Cu)) 300\)',r'\1 350)',s)
old=open('out/refined.dsn').read();settings=old[old.index('(autoroute_settings'):old.index('(boundary')].replace('(layer_rule In3.Cu (active on)','(layer_rule In3.Cu (active off)');s=s.replace('(boundary',settings+'(boundary',1)
open(filename,'w').write(s)
