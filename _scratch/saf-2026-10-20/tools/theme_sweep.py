import os
import subprocess
import time
import xml.etree.ElementTree as ET

SERIAL = "02888C1205441540"
BASE = r"F:/workspace/pi-mobile/_scratch/saf-2026-10-20"
SHOTS = os.path.join(BASE, "theme-sweep")
TMP = os.path.join(BASE, "tmp_ui.xml")
LOG = os.path.join(SHOTS, "sweep.log")

THEMES = [
    ("03", "毛玻璃拟态"), ("05", "夸张极简"), ("06", "现代纯平"),
    ("07", "多维分层"), ("08", "新拟态进化"), ("09", "纯黑 OLED"),
    ("10", "主角中心"), ("11", "功能矩阵"), ("12", "叙事驱动"),
    ("13", "高管驾驶舱"), ("14", "数据高密"), ("15", "有机亲自然"),
    ("16", "孟菲斯波普"), ("17", "蒸汽波"), ("18", "极光弥散"),
    ("19", "粗野主义"), ("20", "拟物硬件"),
]


def sh(args, timeout=40):
    return subprocess.run(["adb", "-s", SERIAL] + args, capture_output=True, timeout=timeout)


def dump_once():
    sh(["shell", "rm -f /sdcard/u.xml"])
    r = sh(["shell", "uiautomator dump /sdcard/u.xml"])
    if b"dumped" not in r.stdout + r.stderr:
        return None
    if os.path.exists(TMP):
        os.remove(TMP)
    sh(["pull", "/sdcard/u.xml", TMP])
    try:
        return ET.parse(TMP).getroot()
    except Exception:
        return None


def dump(retries=4):
    for _ in range(retries):
        root = dump_once()
        if root is not None:
            return root
        time.sleep(0.6)
    return ET.Element("empty")


def find(root, pred):
    for n in root.iter("node"):
        t = (n.get("text") or "") + "\n" + (n.get("content-desc") or "")
        if pred(t):
            return n
    return None


def center(n):
    b = n.get("bounds")
    x1, y1, x2, y2 = [int(v) for v in b.replace("][", ",").strip("[]").split(",")]
    return (x1 + x2) // 2, (y1 + y2) // 2


def tap_xy(x, y, wait=1.2):
    sh(["shell", "input", "tap", str(x), str(y)])
    time.sleep(wait)


def tap_node(n, wait=1.2):
    x, y = center(n)
    tap_xy(x, y, wait)


def sheet_open(root):
    return find(root, lambda t: t.startswith("01\n")) is not None


def open_sheet():
    root = dump()
    if sheet_open(root):
        return root
    for _ in range(3):
        btn = find(root, lambda t: "选择主题" in t)
        if btn is None:
            # settings page may be scrolled away; go settings rail then retry
            tap_xy(95, 772, 1.5)
            root = dump()
            btn = find(root, lambda t: "选择主题" in t)
        if btn is not None:
            tap_node(btn, 1.8)
            root = dump()
            if sheet_open(root):
                return root
            time.sleep(0.8)
            root = dump()
            if sheet_open(root):
                return root
    return root


def main():
    os.makedirs(SHOTS, exist_ok=True)
    logs = []
    for nn, name in THEMES:
        root = open_sheet()
        tile = find(root, lambda t, nn=nn: t.startswith(nn + "\n"))
        if tile is None:
            logs.append("%s FAIL no-tile" % nn)
            print("%s FAIL no-tile" % nn)
            continue
        tap_node(tile, 1.8)
        root = dump()
        close = find(root, lambda t: "关闭" in t)
        if close is not None:
            tap_node(close, 1.2)
        else:
            tap_xy(1788, 498, 1.2)
        label_txt = ""
        for _ in range(3):
            root = dump()
            label = find(root, lambda t: "当前：" in t)
            if label is not None:
                label_txt = label.get("text") or ""
                break
            time.sleep(0.5)
        ok = name in label_txt
        tap_xy(95, 622, 1.5)  # chat
        p = os.path.join(SHOTS, nn + ".png")
        with open(p, "wb") as f:
            f.write(sh(["exec-out", "screencap", "-p"]).stdout)
        tap_xy(95, 772, 1.8)  # settings
        status = "OK" if ok else "MISMATCH"
        line = "%s %s applied=%s" % (nn, status, label_txt.replace("\n", " "))
        logs.append(line)
        print("%s %s" % (nn, status))
    root = open_sheet()
    tile = find(root, lambda t: t.startswith("15\n"))
    if tile is not None:
        tap_node(tile, 1.8)
        root = dump()
        close = find(root, lambda t: "关闭" in t)
        if close is not None:
            tap_node(close, 1.2)
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(logs) + "\n")
    print("DONE", len(logs))


if __name__ == "__main__":
    main()
