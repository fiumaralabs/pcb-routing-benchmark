import json
from ops import call,frame
args={'freeroutingJar':'/benchmark/tools/freerouting-2.6.0.jar','timeout':600,'jobTimeout':540,'maxPasses':30,'keepArtifacts':True,'kicadRules':True,'signalLayers':['F.Cu','In2.Cu','In3.Cu','B.Cu'],'layerTraceCosts':{'F.Cu':1.0,'In2.Cu':1.2,'In3.Cu':2.0,'B.Cu':1.4},'excludeNets':['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL','/Power/U1_SW']}
r=call('autoroute',args);json.dump(r,open('logs/autoroute1.json','w'),indent=2);print(json.dumps(r),flush=True)
frame('route','Freerouting pass 1')
call('refill_zones',{});call('save_board',{});frame('pour','refill after autorouting')
