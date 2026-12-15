import pcbnew as p,json,math,collections,pathlib,re
base=pathlib.Path('hardware/c1');b=p.LoadBoard('out/c1.kicad_pcb');o=p.LoadBoard(str(base/'c1.kicad_pcb'));mm=p.ToMM
f={f.GetReference():f for f in b.GetFootprints()};old={f.GetReference():f for f in o.GetFootprints()}
def pd(f):
 c=f.GetPosition()
 return sorted([{'num':a.GetNumber(),'net':a.GetNetname(),'relative':[round(mm(a.GetPosition().x-c.x),6),round(mm(a.GetPosition().y-c.y),6)],'size':[mm(a.GetSize().x),mm(a.GetSize().y)],'drill':[mm(a.GetDrillSize().x),mm(a.GetDrillSize().y)],'shape':int(a.GetShape()),'attribute':int(a.GetAttribute()),'layers':list(a.GetLayerSet().Seq())} for a in f.Pads()],key=lambda a:a['num'])
def section(s,token):
 i=s.index('('+token);level=0;instr=False;esc=False
 for j in range(i,len(s)):
  c=s[j]
  if instr:
   if esc:esc=False
   elif c=='\\':esc=True
   elif c=='"':instr=False
  elif c=='"':instr=True
  elif c=='(':level+=1
  elif c==')':
   level-=1
   if level==0:return re.sub(r'\s+',' ',s[i:j+1])
pro=json.load(open('out/c1.kicad_pro'));pr0=json.load(open(base/'c1.kicad_pro'))
a={}
a['footprint_count']=len(f);a['all_footprints_on_top']=all(x.GetLayer()==p.F_Cu for x in f.values());a['same_footprint_references']=set(f)==set(old)
a['j20_pad_geometry_numbers_nets_layers_unchanged']=pd(f['J20'])==pd(old['J20']);a['j20_total_pad_count']=len(list(f['J20'].Pads()));a['j20_castellated_pad_count']=sum(z.GetAttribute()==p.PAD_ATTRIB_PTH for z in f['J20'].Pads())
a['j20_position_mm']=[mm(f['J20'].GetPosition().x),mm(f['J20'].GetPosition().y)];a['j20_rotation_degrees']=f['J20'].GetOrientationDegrees()
a['original_stackup_unchanged']=section(pathlib.Path('out/c1.kicad_pcb').read_text(),'stackup')==section((base/'c1.kicad_pcb').read_text(),'stackup')
a['original_design_settings_unchanged']=pro['board']['design_settings']==pr0['board']['design_settings'];a['original_net_classes_unchanged']=pro['net_settings']==pr0['net_settings'];a['drc_exclusions']=pro['board']['design_settings'].get('drc_exclusions',[])
a['edge_cuts']=[{'type':g.GetClass(),'start':[mm(g.GetStart().x),mm(g.GetStart().y)],'end':[mm(g.GetEnd().x),mm(g.GetEnd().y)]} for g in b.GetDrawings() if g.GetLayer()==p.Edge_Cuts]
a['pad_nets_unchanged']=all(sorted((p.GetNumber(),p.GetNetname()) for p in f[r].Pads())==sorted((p.GetNumber(),p.GetNetname()) for p in old[r].Pads()) for r in f)
a['dnp_references']=[r for r,z in f.items() if z.IsDNP()]
a['dnp_flags_unchanged']=all(z.IsDNP()==old[r].IsDNP() for r,z in f.items())
a['via_net_counts']=dict(collections.Counter(v.GetNetname() for v in b.GetTracks() if isinstance(v,p.PCB_VIA)))
a['crystal_and_usb_nets']={}
for net in ['/Host and flash/HOST_XC1','/Host and flash/HOST_XC2','/Host and flash/HOST_XL1','/Host and flash/HOST_XL2','/MODEM_USB_DP','/MODEM_USB_DN']:
 t=[t for t in b.GetTracks() if t.GetNetname()==net];a['crystal_and_usb_nets'][net]={'length_mm':round(sum(mm(t.GetLength()) for t in t if not isinstance(t,p.PCB_VIA)),4),'vias':sum(isinstance(t,p.PCB_VIA) for t in t),'layers':sorted(set(b.GetLayerName(t.GetLayer()) for t in t if not isinstance(t,p.PCB_VIA)))}
print(json.dumps(a,indent=2))
