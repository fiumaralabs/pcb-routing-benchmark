# rasterize an SVG to PNG (read-only helper): png.py in.svg out.png [width]
import sys, cairosvg
cairosvg.svg2png(url=sys.argv[1], write_to=sys.argv[2], output_width=int(sys.argv[3]) if len(sys.argv) > 3 else 2000, background_color="white")
