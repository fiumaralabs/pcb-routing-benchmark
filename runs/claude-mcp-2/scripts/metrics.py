import pcbnew,sys,json,math,statistics
b=pcbnew.LoadBoard(sys.argv[1])
bb=b.GetBoardEdgesBoundingBox(); W,H=bb.GetWidth()/1e6,bb.GetHeight()/1e6
vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
trk=[t for t in b.GetTracks() if t.Type()!=pcbnew.PCB_VIA_T]
L=sum(t.GetLength() for t in trk)/1e6
rf={}
for n in ['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL']:
    ts=[t for t in trk if t.GetNetname()==n]
    rf[n]={'vias':sum(1 for v in vias if v.GetNetname()==n),'length_mm':round(sum(t.GetLength() for t in ts)/1e6,3),'widths_mm':sorted({round(t.GetWidth()/1e6,3) for t in ts}),'layers':sorted({t.GetLayerName() for t in ts})}
dec=[]
for f in b.GetFootprints():
    if not f.GetReference().startswith('C'): continue
    for p in f.Pads():
        n=p.GetNetname()
        if not n or n=='GND' or not p.GetNumber(): continue
        best=None
        for g in b.GetFootprints():
            if not g.GetReference().startswith('U'): continue
            for q in g.Pads():
                if q.GetNetname()==n:
                    d=(p.GetPosition()-q.GetPosition()).EuclideanNorm()/1e6
                    if best is None or d<best[0]: best=(d,g.GetReference()+'.'+q.GetNumber())
        if best: dec.append((f.GetReference(),n,round(best[0],2),best[1]))
pw={}
for n in ['VIN','VDD_HOST_1V8','/Power/U1_SW','MODEM_IO_1V8']:
    ws=[t.GetWidth()/1e6 for t in trk if t.GetNetname()==n]
    pw[n]={'min':min(ws) if ws else None,'max':max(ws) if ws else None,'len':round(sum(t.GetLength() for t in trk if t.GetNetname()==n)/1e6,2)}
out={'board_mm':[round(W,2),round(H,2)],'area_mm2':round(W*H,1),'vias':len(vias),'via_in_pad_manual':3,'tracks':len(trk),'track_length_mm':round(L,1),
     'track_length_by_layer':{ln:round(sum(t.GetLength() for t in trk if t.GetLayerName()==ln)/1e6,1) for ln in ['F.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu','In1.Cu']},
     'rf':rf,'decoupling':dec,'decoupling_median_mm':round(statistics.median(d[2] for d in dec),2),'power_tracks':pw,
     'bottom_parts':[f.GetReference() for f in b.GetFootprints() if f.GetLayer()==pcbnew.B_Cu]}
print(json.dumps(out,indent=1))
