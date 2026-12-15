import json,sys,urllib.request

def call(name,arguments=None):
 data=json.dumps({'name':name,'arguments':arguments or {}}).encode()
 with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:3210',data=data,headers={'Content-Type':'application/json'}),timeout=7200) as response:
  result=json.load(response)
 if result.get('isError'): raise RuntimeError(json.dumps(result))
 content=result.get('content',[])
 texts=[c['text'] for c in content if c['type']=='text']
 if len(texts)==1:
  try:return json.loads(texts[0])
  except ValueError:return texts[0]
 return result
if __name__=='__main__':print(json.dumps(call(sys.argv[1],json.loads(sys.argv[2]) if len(sys.argv)>2 else {}),indent=2))
