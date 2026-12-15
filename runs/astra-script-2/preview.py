from pathlib import Path
import resvg_py,sys
inp=sys.argv[1]
svg=Path(inp).read_text()
svg=svg.replace('mm"','"')
Path(sys.argv[2]).write_bytes(resvg_py.svg_to_bytes(svg_string=svg,width=int(sys.argv[3]),background=sys.argv[4] if len(sys.argv)>4 else '#12151a'))
