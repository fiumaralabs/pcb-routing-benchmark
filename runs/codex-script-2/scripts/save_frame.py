import sys
exec(open('scripts/preroute.py').read().split("conn('J1'")[0])
save(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'route')
