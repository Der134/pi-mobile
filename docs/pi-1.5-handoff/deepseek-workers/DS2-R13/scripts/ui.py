import json, subprocess, time
from pathlib import Path

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROID = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SER = "02888C1205441540"
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382") / "evidence"

def _run(args, timeout=120):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)

def shell(cmd, timeout=90):
    return _run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def _decode(raw):
    for enc in ("utf-8", "gbk"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")

def nodes():
    p = subprocess.run([ANDROID, "layout", "--device", SER, "--full"], capture_output=True, timeout=120)
    text = _decode(p.stdout)
    start = text.find('[{')
    if start < 0: return []
    try: tree = json.loads(text[start:])
    except Exception: return []
    out = []
    def walk(n):
        out.append(n)
        for c in n.get("children") or []: walk(c)
    for w in tree:
        if w.get("type") == "APPLICATION":
            for c in w.get("content") or []: walk(c)
    return out

def label(n):
    return " ".join(x for x in [n.get("text"), n.get("content-desc"), n.get("hint")] if x)

def clickable(n):
    return "CLICKABLE" in (n.get("interactions") or [])

def tap(want, exact=False, max_len=60):
    for n in nodes():
        if not clickable(n): continue
        lab = label(n)
        if not lab: continue
        if (lab == want) if exact else (want in lab and len(lab) <= max_len):
            x, y = [int(v) for v in n["center"].strip("[]").split(",")]
            shell("input tap %d %d" % (x, y))
            return lab
    return None

def dump(tag):
    out = []
    for n in nodes():
        lab = label(n)
        if lab:
            out.append({"class": (n.get("class") or "").split(".")[-1], "label": lab,
                        "clickable": clickable(n), "center": n.get("center"),
                        "checked": n.get("checked"), "selected": n.get("selected")})
    (EVID / ("ui-" + tag + ".json")).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out

def screenshot(name):
    p = _run(["exec-out", "screencap", "-p"])
    (EVID / (name + ".png")).write_bytes(p.stdout)
    return len(p.stdout)


