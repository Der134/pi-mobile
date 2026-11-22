import hashlib
import os
import subprocess
import time

SERIAL = "02888C1205441540"
BASE = r"F:/workspace/pi-mobile/_scratch/saf-2026-10-20"
SHOTS = os.path.join(BASE, "theme-sweep")
BTN = (1891, 2280)
CLOSE = (1788, 498)

TILES = {
    "03": (679, 1124), "05": (679, 1374), "06": (1457, 1374),
    "07": (679, 1622), "08": (1457, 1622), "09": (679, 1872),
    "10": (1457, 1869), "11": (679, 2122), "12": (1457, 2122),
    "13": (679, 2364), "14": (1457, 2364), "15": (679, 2614),
    "16": (1457, 2612), "17": (679, 2864), "18": (1457, 2864),
    "19": (679, 3080), "20": (1457, 3080),
}


def sh(args, timeout=40):
    return subprocess.run(["adb", "-s", SERIAL] + args, capture_output=True, timeout=timeout)


def tap(p, wait):
    sh(["shell", "input", "tap", str(p[0]), str(p[1])])
    time.sleep(wait)


def main():
    os.makedirs(SHOTS, exist_ok=True)
    for nn in ["03", "05", "06", "07", "08", "09", "10", "11", "12",
               "13", "14", "15", "16", "17", "18", "19", "20"]:
        tap(BTN, 1.3)
        tap(TILES[nn], 1.5)
        tap(CLOSE, 1.0)
        p = os.path.join(SHOTS, nn + "-settings.png")
        with open(p, "wb") as f:
            f.write(sh(["exec-out", "screencap", "-p"]).stdout)
        print(nn, os.path.getsize(p))
    # restore 15
    tap(BTN, 1.3)
    tap(TILES["15"], 1.5)
    tap(CLOSE, 1.0)
    # uniqueness check
    seen = {}
    dup = []
    for nn in TILES:
        p = os.path.join(SHOTS, nn + "-settings.png")
        if not os.path.exists(p):
            continue
        h = hashlib.md5(open(p, "rb").read()).hexdigest()
        if h in seen:
            dup.append((nn, seen[h]))
        seen[h] = nn
    print("DUP", dup)


if __name__ == "__main__":
    main()
