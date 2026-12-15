import urllib.request,json,sys
q={'name':sys.argv[1],'arguments':json.loads(sys.argv[2]) if len(sys.argv)>2 else {}}
r=urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:32122',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'}),timeout=7200)
print(r.read().decode())
