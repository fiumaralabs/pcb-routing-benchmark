import sys,cairosvg
cairosvg.svg2png(url=sys.argv[1],output_width=int(sys.argv[3]),background_color=(sys.argv[4] if len(sys.argv)>4 else '#111c29'),write_to=sys.argv[2])
