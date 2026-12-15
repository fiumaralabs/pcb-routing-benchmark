import json
from call import call
from frame import frame
r=call('autoroute',{'freeroutingJar':'/benchmark/tools/freerouting-2.6.0.jar','maxPasses':100,'timeout':720,'jobTimeout':600,'keepArtifacts':True,'signalLayers':['F.Cu','In2.Cu','In3.Cu','B.Cu'],'layerTraceCosts':{'In3.Cu':3},'excludeNets':['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL']})
json.dump(r,open('logs/autoroute2-result.json','w'),indent=2)
print(json.dumps(r,indent=2),flush=True)
if r.get('success'):
 print(call('refill_zones'),flush=True)
 print(frame('route','Freerouting pass 2; preserved RF and ground reference layers'),flush=True)
