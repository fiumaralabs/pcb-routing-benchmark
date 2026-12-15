# placement planner: courtyard overlap + castellation keep-in check (no board edits)
import json, math, sys
FP = json.load(open(__file__.replace("plan.py", "fpinfo.json")))
P = {  # ref: (x, y, rot)
 "J20": (100, 100, 0),
 # modem + LTE (U3 pins line up with edge pads 3/4 debug and 6/7 VIN)
 "U3": (97.6, 96.4, 0), "J1": (86.0, 88.95, 90),
 # left strip: debug series R, modem VIN bank
 "R74": (86.9, 94.25, 0), "R75": (86.9, 95.4, 0),
 "C5": (86.9, 96.85, 90), "C7": (87.95, 96.85, 90),
 "C4": (86.9, 101.25, 270), "C6": (87.95, 101.25, 270), "C1": (85.75, 101.3, 270),
 "C2": (86.2, 104.75, 270), "C3": (91.0, 106.45, 0),
 # top strip: SIM2 22R/33pF, modem IO cap, CTS/STATUS series R
 "C28": (91.8, 86.85, 0), "C29": (93.4, 86.85, 0), "R26": (95.2, 86.85, 180), "R25": (97.25, 86.85, 180),
 "R24": (99.3, 86.85, 180), "C27": (101.1, 86.85, 0), "R72": (102.6, 86.85, 0), "C22": (104.4, 86.85, 0),
 "R70": (106.2, 86.85, 0),
 # GNSS bottom-left
 "J10": (86.0, 112.6, 90), "U10": (91.4, 111.0, 180),
 "C81": (95.0, 108.9, 0), "C80": (95.0, 110.0, 0), "R81": (95.0, 111.1, 0), "R80": (95.0, 112.2, 0),
 # buck
 "L1": (98.3, 111.65, 90), "U1": (101.8, 112.4, 180), "C8": (102.0, 110.3, 0), "C9": (98.4, 108.4, 0),
 # SIM1 22R + 33pF below modem SIM1 pins, VOUT cap, POWERKEY/RESET FETs
 "R23": (101.6, 106.4, 270), "R22": (102.75, 106.4, 270), "R21": (103.9, 106.4, 270),
 "C25": (101.6, 108.3, 270), "C24": (102.75, 108.3, 270), "C23": (103.9, 108.3, 270),
 "C26": (95.0, 113.35, 0), "Q1": (108.75, 98.0, 0), "R66": (96.6, 106.0, 0), "R67": (96.6, 107.1, 0), "R27": (100.5, 106.5, 90),
 # host MCU and its DC/DC corner
 "U5": (111.0, 108.0, 90),
 "L3": (105.3, 106.6, 270), "C34": (106.9, 105.95, 270), "C35": (106.9, 107.55, 270), "FB2": (106.9, 109.15, 270),
 "C36": (105.3, 109.2, 270), "C37": (105.3, 110.75, 270), "C39": (106.9, 110.75, 270), "C30": (105.6, 113.0, 0),
 "Y2": (109.5, 113.4, 0), "C31": (112.6, 112.3, 0), "C32": (115.3, 109.9, 90),
 "R90": (113.6, 113.45, 0), "R91": (113.6, 114.55, 0),
 # BLE match + U.FL, 32 MHz crystal, VDD36 cap
 "J2": (111.9, 98.3, 0), "L4": (110.8, 103.55, 90), "L5": (111.9, 102.25, 90), "L6": (111.9, 101.07, 0),
 "C40": (111.95, 103.75, 0), "C41": (113.1, 102.3, 90), "C42": (113.4, 101.1, 0),
 "Y1": (108.3, 102.25, 0), "C33": (108.4, 103.92, 0), "C44": (114.1, 103.5, 90),
 # flash in the right column
 "U8": (111.6, 91.6, 90), "C43": (109.7, 87.2, 0), "R32": (111.6, 86.95, 0), "C45": (113.6, 86.3, 0), "R34": (115.4, 86.9, 90),
 "R30": (109.7, 95.82, 0), "R31": (112.0, 95.82, 0), "R33": (113.9, 95.82, 0),
 # modem UART/STATUS 1k column right of U3, reset parts
 "R71": (107.48, 92.0, 90), "R69": (107.48, 95.9, 90), "R68": (107.48, 97.4, 90), "R73": (107.48, 98.9, 90),
 }
def rect(ref, x, y, r):
    d = FP[ref]; pts = [(d["x0"], d["y0"]), (d["x1"], d["y0"]), (d["x0"], d["y1"]), (d["x1"], d["y1"])]
    t = math.radians(r); c, s = round(math.cos(t)), round(math.sin(t))
    q = [(x + px*c + py*s, y - px*s + py*c) for px, py in pts]
    return (min(a for a, _ in q), min(b for _, b in q), max(a for a, _ in q), max(b for _, b in q))
def padpos(ref, num):
    x, y, r = P[ref]; px, py, n = FP[ref]["pads"][num]
    t = math.radians(r); c, s = round(math.cos(t)), round(math.sin(t))
    return (round(x + px*c + py*s, 3), round(y - px*s + py*c, 3), n)
KEEP = [(-1e9, 91.245, 85.0, 108.755), (115.0, 91.245, 1e9, 108.755), (91.245, -1e9, 108.755, 86.0), (89.245, 114.0, 106.755, 1e9)]
def inter(a, b, m=0.0): return a[0] < b[2]-m and b[0] < a[2]-m and a[1] < b[3]-m and b[1] < a[3]-m
if __name__ == "__main__":
    R = {k: rect(k, *v) for k, v in P.items() if k != "J20"}
    missing = sorted(set(FP) - set(P)); print("unplaced:", " ".join(missing))
    bad = 0
    for i, a in enumerate(sorted(R)):
        ra = R[a]
        if ra[0] < 83.75 or ra[2] > 116.25 or ra[1] < 84.75 or ra[3] > 115.25: print("OUT", a, [round(v,2) for v in ra]); bad += 1
        for k in KEEP:
            if inter(ra, k): print("KEEPIN", a, [round(v,2) for v in ra]); bad += 1
        for b in sorted(R)[i+1:]:
            if inter(ra, R[b], 0.001): print("OVERLAP", a, b); bad += 1
    print("issues:", bad)
    for q in sys.argv[1:]:
        ref, num = q.split("."); print(q, padpos(ref, num))
