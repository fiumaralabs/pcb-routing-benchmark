import json
from ops import call,frame
p=json.load(open('placement.json'));m=json.load(open('refinement.json'))
r=call('check_courtyard_overlaps',{'refs':[r for r in p if r!='J20'],'positions':m});assert not r['overlaps'],r
preserve={'/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL','/Power/U1_SW'}
nets={z['net'] for f in json.load(open('current-geometry.json')) for z in f['pads'] if z['net'] and not z['net'].startswith('unconnected')}
for net in sorted(nets-preserve):call('delete_trace',{'net':net,'includeVias':net!='GND'})
call('save_board',{});frame('route','clear first-pass signal routes for refinement')
for r,(x,y,a) in m.items():
 call('batch_move_components',{'moves':{r:{'x':x,'y':y,'rotation':a}},'save':True});frame('place','refine '+r)
p.update(m);p['L1']=[4,22.8,180];json.dump(p,open('placement.json','w'),indent=2)
