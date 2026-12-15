import json,subprocess
from ops import call,frame,ROOT,BOARD
call('delete_trace',{'traceUuid':'b82dc82b-be16-4f29-899e-32dbc940a640'})
net='/GNSS/GNSS_ANT';call('delete_trace',{'net':net})
pts=[(5.9,25.65),(6.4,25.65),(6.75,26),(8.975,26)]
for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':.199,'layer':'F.Cu'})
call('refill_zones',{});call('save_board',{});frame('route','clear GNSS RF and modem ground via')
with open('logs/drc-preroute2.log','w') as f:subprocess.run(['kicad-cli','pcb','drc','--severity-all','--schematic-parity','--format','json','-o','logs/drc-preroute2.json',str(BOARD)],stdout=f,stderr=f,check=True)
drc=json.load(open('logs/drc-preroute2.json'));errors=[v for v in drc['violations'] if v['severity']=='error'];assert not errors,errors
args={'freeroutingJar':'/benchmark/tools/freerouting-2.6.0.jar','timeout':900,'jobTimeout':840,'maxPasses':80,'keepArtifacts':True,'kicadRules':True,'signalLayers':['F.Cu','In2.Cu','In3.Cu','B.Cu'],'layerTraceCosts':{'F.Cu':1.0,'In2.Cu':1.2,'In3.Cu':2.0,'B.Cu':1.4},'excludeNets':['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL','/Power/U1_SW','/Host and flash/HOST_XC1','/Host and flash/HOST_XC2','/Host and flash/HOST_XL1','/Host and flash/HOST_XL2']}
print('Starting second autoroute',flush=True)
r=call('autoroute',args);json.dump(r,open('logs/autoroute2.json','w'),indent=2);print(json.dumps(r),flush=True)
frame('route','Freerouting pass 2 with host escape vias')
call('refill_zones',{});call('save_board',{});frame('pour','refill second route pass')
