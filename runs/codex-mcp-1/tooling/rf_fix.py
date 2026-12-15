exec(open('tooling/route_rf.py').read().split("connect('J1'")[0])
a,net=pad('J2',1);b,_=pad('L6',2);route(net,[a,[29.2,11],[31,12.8],b])
a,net=pad('C42',1);route(net,[[31,13],a])
a,net=pad('U5',31);b,_=pad('L4',1);route(net,[a,[29.02,19.7],b])
