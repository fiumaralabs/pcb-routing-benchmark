import json,ast,subprocess
from ops import call,frame,BOARD
call('delete_trace',{'traceUuid':'309bd292-eb4a-408d-b6bc-cc370132b1fa'})
call('refill_zones',{});call('save_board',{});frame('pour','remove conflicting redundant ground via')
with open('logs/drc-preroute3.log','w') as f:subprocess.run(['kicad-cli','pcb','drc','--severity-all','--schematic-parity','--format','json','-o','logs/drc-preroute3.json',str(BOARD)],stdout=f,stderr=f,check=True)
drc=json.load(open('logs/drc-preroute3.json'));assert not [v for v in drc['violations'] if v['severity']=='error']
t=ast.parse(open('scripts/start_route2.py').read());args=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(v,ast.Name) and v.id=='args' for v in n.targets));args.update(timeout=600,jobTimeout=540,maxPasses=80)
print('Starting third autoroute',flush=True)
r=call('autoroute',args);json.dump(r,open('logs/autoroute3.json','w'),indent=2);print(json.dumps(r),flush=True)
frame('route','Freerouting pass 3 with complete host escapes')
call('refill_zones',{});call('save_board',{});frame('pour','refill completed routing')
