export TMPDIR="$PWD/tmp"
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$PWD/tmp"
export XDG_CACHE_HOME="$PWD/tmp"
export CLANG_MODULE_CACHE_PATH="$PWD/tmp/clang"
export KPY="/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
function boardpython { "$KPY" "$@" 2>>logs/pcbnew.log; }
export UV_CACHE_DIR="$PWD/tmp/uv-cache" UV_PYTHON_DOWNLOADS=never UV_NO_PROGRESS=1
function auxpython { DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:/usr/lib" PYTHONPATH="$PWD/tmp/pkgs" python3 "$@"; }
