import json
from ops import call,frame
m={'U3':[14,11.6,0],'L1':[4,22.45,180],'U10':[3.9,27.15,0],'C22':[19,2.3,180]}
p=json.load(open('placement.json'));r=call('check_courtyard_overlaps',{'refs':[r for r in p if r!='J20'],'positions':m});print(json.dumps(r),flush=True);assert not r['overlaps'],r
for ref,(x,y,a) in m.items():call('batch_move_components',{'moves':{ref:{'x':x,'y':y,'rotation':a}},'save':True})
frame('place','GNSS castellation clearance correction')
for net,pts,w in [('/GNSS/GNSS_ANT',[(5.9,25.65),(6.6,25.65),(6.95,26),(8.975,26)],.199),('/Host and flash/HOST_XC1',[(28.4,21.2375),(28.4,21.85),(28.79,22.24),(28.79,23.84),(29.45,24.5)],.127)]:
 call('delete_trace',{'net':net})
 for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':w,'layer':'F.Cu'})
 call('save_board',{});frame('route','refine '+net)
p.update(m);json.dump(p,open('placement.json','w'),indent=2)
call('refill_zones',{});call('save_board',{});frame('pour','refill critical routes')
