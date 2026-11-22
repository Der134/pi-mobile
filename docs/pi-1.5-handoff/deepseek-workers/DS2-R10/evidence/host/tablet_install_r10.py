import json, subprocess, sys, time
from pathlib import Path

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROID = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SER = "02888C1205441540"
APK = r"F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\deepseek-workers\\DS2-R10\\artifacts\\pipocket-r10-debug.apk"
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775")
EVID = EVID / "evidence" / "evidence"
CONFIRM = ["继续安装", "仍要安装", "允许安装", "安装", "允许", "确定", "下一步", "继续", "了解风险"]
DENY = ["取消", "拒绝", "放弃", "暂不", "关闭应用"]

def dump_all():
    p = subprocess.run([ANDROID, "layout", "--device", SER, "--full"], capture_output=True, timeout=120)
    try: text = p.stdout.decode("utf-8")
    except UnicodeDecodeError: text = p.stdout.decode("gbk")
    start = text.find('[{"window-title"')
    if start < 0: return []
    try: return json.loads(text[start:])
    except Exception: return []

def label(n):
    return " ".join(x for x in [n.get("text"), n.get("content-desc"), n.get("hint")] if x)

def main():
    proc = subprocess.Popen([ADB, "-s", SER, "install", "-r", APK], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    t0 = time.monotonic(); n = 0; log = []
    while time.monotonic() - t0 < 150:
        if proc.poll() is not None: break
        time.sleep(1.2)
        tree = dump_all()
        wins = [(w.get("type"), w.get("window-title")) for w in tree]
        cands = []
        for w in tree:
            def walk(x):
                cands.append((w.get("type"), w.get("window-title"), x))
                for c in x.get("children") or []: walk(c)
            for c in w.get("content") or []: walk(c)
        shown = []
        for wt, title, x in cands:
            lab = label(x)
            if not lab: continue
            if "CLICKABLE" not in (x.get("interactions") or []): continue
            shown.append((wt, title, x.get("class"), lab[:80], x.get("center")))
        n += 1
        if n % 3 == 1:
            print("round", n, "windows:", wins, flush=True)
            print(" clickable:", json.dumps(shown, ensure_ascii=False)[:2000], flush=True)
        hits = [s for s in shown if any(c == s[3] or s[3].startswith(c) for c in CONFIRM)]
        hits = [h for h in hits if not any(d in h[3] for d in DENY)]
        if hits:
            best = hits[0]
            x, y = [int(v) for v in best[4].strip("[]").split(",")]
            shot = EVID / ("tablet-install-ui-%d.png" % n)
            p = subprocess.run([ADB, "-s", SER, "exec-out", "screencap", "-p"], capture_output=True, timeout=60)
            shot.write_bytes(p.stdout)
            print("TAP", best[3], "at", x, y, "window", best[1], "shot", shot, flush=True)
            subprocess.run([ADB, "-s", SER, "shell", "input", "tap", str(x), str(y)], capture_output=True)
            time.sleep(1.5)
    out = proc.stdout.read() if proc.stdout else ""
    rc = proc.wait(timeout=60)
    print("install exit", rc, flush=True)
    print(out.strip()[-1500:], flush=True)

main()