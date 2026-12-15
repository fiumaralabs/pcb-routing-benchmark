"""Read-only KiCad connectivity check on the reconstructed route prefixes."""
import pcbnew as k,sys,json
from pathlib import Path
batch=json.load(open(sys.argv[1]))
s={}
for fn in batch:
    board=k.LoadBoard(fn)
    board.BuildConnectivity()
    s[fn]=board.GetConnectivity().GetUnconnectedCount(False)
    del board
print(json.dumps(s))
