import pcbnew as p,json,math
b=p.LoadBoard('out/c1.kicad_pcb');src=p.LoadBoard('hardware/c1/c1.kicad_pcb')
def signature(board):return sorted((f.GetReference(),q.GetNumber(),q.GetNetname()) for f in board.GetFootprints() for q in f.Pads())
fs={f.GetReference():f for f in b.GetFootprints()};sfs={f.GetReference():f for f in src.GetFootprints()}
def jgeom(f):
 return sorted((q.GetNumber(),q.GetNetname(),q.GetPosition().x-f.GetPosition().x,q.GetPosition().y-f.GetPosition().y,q.GetSize().x,q.GetSize().y,q.GetDrillSize().x,q.GetDrillSize().y,q.GetOrientationDegrees(),q.GetLayerSet().FmtHex()) for q in f.Pads())
violations=[];bounds={}
for r,f in fs.items():
 if r=='J20':continue
 box=f.GetBoundingBox(False,False);x1,y1,x2,y2=[p.ToMM(z) for z in [box.GetLeft(),box.GetTop(),box.GetRight(),box.GetBottom()]];bounds[r]=[x1,y1,x2,y2]
 if x1<0 or y1<0 or x2>33 or y2>31:violations.append([r,'outside outline'])
 if y2>6.745 and y1<24.255 and (x1<1.5-1e-6 or x2>31.5+1e-6):violations.append([r,'side castellation keep-in'])
 if y1<1.5-1e-6 and x2>7.745 and x1<25.255:violations.append([r,'top castellation keep-in'])
 if y2>29.5+1e-6 and x2>5.745 and x1<23.255:violations.append([r,'bottom castellation keep-in'])
orig=json.load(open('hardware/c1/c1.kicad_pro'));new=json.load(open('out/c1.kicad_pro'))
a={'pad_net_parity_preserved':signature(b)==signature(src),'j20_geometry_and_pad_order_preserved':jgeom(fs['J20'])==jgeom(sfs['J20']),'footprints':len(fs),'all_78_on_top':len(fs)==78 and all(not f.IsFlipped() for f in fs.values()),'copper_layers':b.GetCopperLayerCount(),'castellation_keepin_violations':violations,'project_design_rules_preserved':orig['board']['design_settings']['rules']==new['board']['design_settings']['rules'],'project_netclasses_preserved':orig['net_settings']==new['net_settings'],'edge_cuts_segments':sum(s.GetLayer()==p.Edge_Cuts for s in b.Drawings()),'reference_plane_signal_tracks':sum(not isinstance(t,p.PCB_VIA) and t.GetLayer()==p.In1_Cu and t.GetNetname()!='GND' for t in b.GetTracks()),'bottom_signal_tracks':sum(not isinstance(t,p.PCB_VIA) and t.GetLayer()==p.B_Cu and t.GetNetname()!='GND' for t in b.GetTracks())}
json.dump(a,open('verification.json','w'),indent=2);print(json.dumps(a,indent=2))
