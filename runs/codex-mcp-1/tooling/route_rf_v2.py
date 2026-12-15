exec(open('tooling/route_rf.py').read().split("connect('J1'")[0])
a,net=pad('U5',31);b,_=pad('L4',1);route(net,[a,[29.02,19.7],b])
connect('L4',2,'L5',1)
connect('L5',2,'L6',1)
a,net=pad('J2',1);b,_=pad('L6',2);route(net,[a,[31,12.025],b])
for r,point in [('C40',[31,16.17]),('C41',[31,14.52]),('C42',[31,13])]:
 a,net=pad(r,1);route(net,[point,a])
