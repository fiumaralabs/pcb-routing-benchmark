import sys
sys.path.insert(0, '/benchmark/tools/mcp-pydeps')
import cairosvg
cairosvg.svg2png(url=sys.argv[1], write_to=sys.argv[2], output_width=int(sys.argv[3]) if len(sys.argv) > 3 else 1400, background_color=sys.argv[4] if len(sys.argv) > 4 else None)
