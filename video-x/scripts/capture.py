# Render scene.html (which defines window.render(t), window.FPS and window.ready resolving to the total seconds)
# frame by frame and encode an MP4.
# usage: scripts/run contest|hero [--range startFrame endFrame] [--still t1,t2,...] [--out name.mp4]
# env PW_CHROME=/path/to/chrome-headless-shell to use an already-cached browser build.
import base64, functools, http.server, os, subprocess, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
kind = sys.argv[1]
OUT = os.path.join(HERE, "qa",kind)
os.makedirs(OUT, exist_ok=True)
name = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "video.mp4"

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HERE)
handler.log_message = lambda *a: None
http.server.ThreadingHTTPServer.request_queue_size = 64
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_address[1]}/scene.html?{kind}"


def grab(page, t):
    return base64.b64decode(page.evaluate(
        f"(render({t}), document.querySelector('canvas').toDataURL('image/png').split(',')[1])"))


with sync_playwright() as p:
    kw = {"executable_path": os.environ["PW_CHROME"]} if os.environ.get("PW_CHROME") else {}
    page = p.chromium.launch(**kw).new_page()
    page.on("pageerror", lambda e: print(e))
    page.goto(url)
    for attempt in range(3):
        try:
            total = page.evaluate("window.ready")
            break
        except Exception as e:
            if "Failed to fetch" not in str(e) or attempt==2: raise
            page.reload()
    fps = page.evaluate("window.FPS")
    print(f"total {total:.2f}s")
    if "--still" in sys.argv:
        for t in sys.argv[sys.argv.index("--still") + 1].split(","):
            open(os.path.join(OUT, f"still-{float(t):07.3f}.png"), "wb").write(grab(page, float(t)))
        sys.exit(0)
    start, n = 0, int(total * fps)
    if "--range" in sys.argv:
        j = sys.argv.index("--range")
        start,n = map(int,sys.argv[j+1:j+3])
    limit=["-maxrate","8750k","-bufsize","9500k"] if kind=="contest" else ["-maxrate","11000k","-bufsize","12000k"]
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
         "-c:v", "libx264", "-preset","medium", "-threads","4","-crf","16",*limit,"-g","120","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         os.path.join(OUT, name)], stdin=subprocess.PIPE)
    for i in range(start,n):
        ff.stdin.write(grab(page, i / fps))
        if i % 150 == 0:
            print(f"frame {i}/{n}", flush=True)
    ff.stdin.close()
    assert ff.wait()==0
    print("done", os.path.join(OUT, name))
