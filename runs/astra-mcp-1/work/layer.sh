export TMPDIR="$PWD/tmp"
kicad-cli pcb export svg --layers "$1" --mode-single --fit-page-to-board --exclude-drawing-sheet -o "tmp/$2.svg" out/c1.kicad_pcb 2>>logs/export.log
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib PYTHONPATH=tmp/deps python3 -c 'import sys,cairosvg; cairosvg.svg2png(url="tmp/"+sys.argv[1]+".svg",output_width=int(sys.argv[2]),background_color="#111b24",write_to="tmp/"+sys.argv[1]+".png")' "$2" "${3:-1450}" 
