# 手机（PMA110 1440x3168, 360dp）当前主题 5 项检查——不碰主题选择器
# 重点：窄屏下「模型/思考/上下文/金额/条数」是否仍在一行（用户硬要求）
import io
import os
import re
import statistics
import subprocess
import time
from PIL import Image, ImageChops

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '3B1647011PA00000'
PKG = 'com.pipocket.pipoc'
OUT = r'F:\workspace\pi-mobile\_scratch\phone-sweep-2026-10-08'
os.makedirs(OUT, exist_ok=True)
NAV = {'engine': (180, 3040), 'chat': (900, 3040), 'settings': (1260, 3040)}


def sh(*a):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=90).stdout.decode('utf-8', 'ignore')


def tap(x, y, w=1.2):
    sh('input', 'tap', str(int(x)), str(int(y))); time.sleep(w)


def swipe(x1, y1, x2, y2, ms=280, w=0.45):
    sh('input', 'swipe', str(x1), str(y1), str(x2), str(y2), str(ms)); time.sleep(w)


def shot(n):
    p = os.path.join(OUT, n)
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', p], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(p).convert('RGB')


def med(img, cx, cy, r=5):
    px = img.load()
    v = [px[x, y] for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)]
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


def dump_nodes():
    sh('uiautomator', 'dump', '/sdcard/ui.xml')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/ui.xml', OUT + r'\ui.xml'], capture_output=True)
    xml = io.open(OUT + r'\ui.xml', encoding='utf-8', errors='ignore').read()
    out = []
    for m in re.finditer(r'class="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        x1, y1, x2, y2 = map(int, m.groups()[1:])
        out.append((m.group(1), x1, y1, x2, y2))
    return out


def diff(a, b, box):
    ca, cb = a.crop(box), b.crop(box)
    h = ImageChops.difference(ca, cb).convert('L').histogram()
    return round(sum(h[24:]) / float(ca.width * ca.height), 4)


sh('am', 'force-stop', PKG); time.sleep(0.7)
sh('am', 'start', '-n', PKG + '/com.pipocket.pipocket.MainActivity'); time.sleep(8.5)
tap(*NAV['chat'], 1.6)
chat = shot('ph_chat.png')
rec = {}
rec['bg'] = '#%02X%02X%02X' % med(chat, 100, 1200)
# 第 2 行控件（手机 dump 里 Button/View 的 y 带）
nodes = [(c, x1, y1, x2, y2) for (c, x1, y1, x2, y2) in dump_nodes() if 100 < y1 < 420]
btns = [(x1, y1, x2, y2) for (c, x1, y1, x2, y2) in nodes if c.endswith('Button')]
ys = sorted((b[1], b[3]) for b in btns)
rec['row2_btns'] = len(ys)
rec['one_line'] = bool(ys) and (max(a for a, _ in ys) < min(b for _, b in ys) + 16)
if ys:
    rec['row2_y'] = '%d-%d' % (min(a for a, _ in ys), max(b for _, b in ys))
    rec['row2_x'] = '%d..%d' % (min(b[0] for b in btns), max(b[2] for b in btns))
    rec['screen_w'] = chat.width
row = sorted(btns, key=lambda b: b[0])
for idx, key in ((2, 'ctx'), (3, 'cost')):
    if len(row) > idx:
        b = row[idx]
        tap((b[0] + b[2]) // 2, (b[1] + b[3]) // 2, 1.2)
        after = shot('ph_%s.png' % key)
        rec[key + '_diff'] = diff(chat, after, (0, 120, 1440, 2200))
        tap(700, 1500, 0.5)
tap(*NAV['engine'], 1.4)
for _ in range(4):
    swipe(720, 2200, 720, 700)
a = shot('ph_engine.png')
swipe(720, 2200, 720, 700)
rec['engine_stable'] = diff(a, shot('ph_engine2.png'), (0, 120, 1440, 2900))
tap(*NAV['settings'], 1.4)
shot('ph_settings.png')
print(rec, flush=True)
