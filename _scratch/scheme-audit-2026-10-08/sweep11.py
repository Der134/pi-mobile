# v11：按「与面板背景的色差」检测卡片（深/浅卡都可）→ 底色匹配 canvas → 点击 → 选后校验
import io
import os
import re
import statistics
import subprocess
import sys
import time
from collections import Counter
from PIL import Image, ImageChops

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'
SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
RAIL = {'engine': (80, 330), 'chat': (80, 625), 'settings': (80, 765)}
PICK = (3026, 1338)

s = io.open(SPEC, encoding='utf-8').read()
TOK = {}
for b in re.split(r'\n\s*PiThemeSpec\(', s)[1:]:
    mid = re.search(r"id:\s*'([a-z0-9]+)'", b)
    mn = re.search(r'num:\s*(\d+)', b)
    mc = re.search(r'\bcanvas:\s*0x([0-9A-Fa-f]{8})', b)
    if mid and mn and mc:
        h = mc.group(1)
        TOK[int(mn.group(1))] = (mid.group(1), (int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16)))


def sh(*a):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=90).stdout.decode('utf-8', 'ignore')


def tap(x, y, w=1.3):
    sh('input', 'tap', str(int(x)), str(int(y))); time.sleep(w)


def swipe(x1, y1, x2, y2, ms=400, w=0.8):
    sh('input', 'swipe', str(x1), str(y1), str(x2), str(y2), str(ms)); time.sleep(w)


def shot(n):
    p = os.path.join(OUT, n)
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', p], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(p).convert('RGB')


def med(img, cx, cy, r=6):
    px = img.load()
    v = [px[x, y] for x in range(int(cx - r), int(cx + r + 1)) for y in range(int(cy - r), int(cy + r + 1))]
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


def dimmed(img):
    return sum(img.load()[1600, 120]) < 600


def reset():
    sh('am', 'force-stop', PKG); time.sleep(0.8)
    sh('am', 'start', '-n', PKG + '/com.pipocket.pipocket.MainActivity'); time.sleep(8.5)


def sheet_bg(img):
    """面板背景 = 中心区域出现最多的量化色。"""
    px = img.load()
    c = Counter()
    for y in range(300, 1900, 12):
        for x in range(1000, 3100, 12):
            p = px[x, y]
            c[(p[0] // 8 * 8, p[1] // 8 * 8, p[2] // 8 * 8)] += 1
    return c.most_common(1)[0][0]


def detect_boxes(img):
    """按与面板背景的色差找卡片（深浅通吃）。返回 (x1,y1,x2,y2) 列表。"""
    bg = sheet_bg(img)
    px = img.load()
    w, h = img.size
    tol = 14

    def diff(p):
        return max(abs(p[i] - bg[i]) for i in range(3))

    rowspan = []
    for y in range(280, h - 140, 6):
        run = 0
        best = 0
        for x in range(980, min(w, 3160), 10):
            if diff(px[x, y]) > tol:
                run += 10
                best = max(best, run)
            else:
                run = 0
        rowspan.append((y, best))
    bands, cur = [], None
    for y, best in rowspan:
        if best > 250:
            cur = [y, y] if cur is None else [cur[0], y]
        elif cur:
            bands.append(tuple(cur)); cur = None
    if cur:
        bands.append(tuple(cur))
    boxes = []
    for y0, y1 in bands:
        if y1 - y0 < 80:
            continue
        ym = (y0 + y1) // 2
        start, cols = None, []
        for x in range(980, min(w, 3160), 8):
            if diff(px[x, ym]) > tol:
                start = x if start is None else start
            else:
                if start is not None and x - start > 240:
                    cols.append((start, x))
                start = None
        if start is not None and (min(w, 3160) - start) > 240:
            cols.append((start, min(w, 3160)))
        for x0, x1 in cols:
            boxes.append((x0, y0, x1, y1))
    boxes.sort(key=lambda b: ((b[1] + b[3]) // 2 // 40, b[0]))
    return boxes


def select_theme(num):
    """在可见/可滚到的卡片里，找到底色 ≈ 目标 canvas 的那张并点击。"""
    want = TOK[num][1]
    for scr in range(5):
        img = shot('_grid_%d.png' % scr)
        boxes = detect_boxes(img)
        best, bd = None, 10 ** 9
        for b in boxes:
            c = med(img, b[0] + 40, (b[1] + b[3]) // 2, 5)
            d = max(abs(c[i] - want[i]) for i in range(3))
            if d < bd:
                bd, best = d, b
        print('   scr%d: %d boxes, best Δ%d' % (scr, len(boxes), bd), flush=True)
        if best and bd <= 22:
            tap((best[0] + best[2]) // 2, (best[1] + best[3]) // 2, 1.4)
            return True
        swipe(1600, 1700, 1600, 700, 300, 0.9)
    return False


def open_picker():
    tap(*RAIL['settings'], 1.8)
    for _ in range(6):
        swipe(1600, 1700, 1600, 600, 260, 0.45)
    tap(*PICK, 2.4)
    return dimmed(shot('_pk.png'))


def close_picker():
    for _ in range(3):
        sh('input', 'keyevent', '4'); time.sleep(0.9)
        if not dimmed(shot('_cl.png')):
            return True
    return False


rows = []
for num in [int(x) for x in sys.argv[1:]] or [17, 18, 20, 22]:
    rec = {'n': num, 'id': TOK[num][0]}
    reset()
    if not open_picker():
        rec['err'] = 'picker-fail'; rows.append(rec); print(rec, flush=True); continue
    rec['picked'] = select_theme(num)
    rec['closed'] = close_picker()
    tap(*RAIL['chat'], 1.5)
    chat = shot('t%02d_chat.png' % num)
    got = med(chat, 200, 1200)
    rec['bg'] = '#%02X%02X%02X' % got
    rec['delta'] = max(abs(got[i] - TOK[num][1][i]) for i in range(3))
    if rec['picked'] and rec['delta'] <= 22:
        btns = []
        sh('uiautomator', 'dump', '/sdcard/ui.xml')
        subprocess.run([ADB, '-s', T, 'pull', '/sdcard/ui.xml', OUT + r'\ui.xml'], capture_output=True)
        xml = io.open(OUT + r'\ui.xml', encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'class="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
            if m.group(1).endswith('Button'):
                x1, y1, x2, y2 = map(int, m.groups()[1:])
                if 150 < y1 < 470:
                    btns.append((x1, y1, x2, y2))
        ys = sorted((b[1], b[3]) for b in btns)
        rec['btns'] = len(ys)
        rec['one_line'] = bool(ys) and (max(a for a, _ in ys) < min(b for _, b in ys) + 16)
        row = sorted(btns, key=lambda b: b[0])
        for idx, key in ((2, 'ctx'), (3, 'cost')):
            if len(row) > idx:
                b = row[idx]
                tap((b[0] + b[2]) // 2, (b[1] + b[3]) // 2, 1.3)
                after = shot('t%02d_%s.png' % (num, key))
                ca, cb = chat.crop((900, 200, 3200, 1600)), after.crop((900, 200, 3200, 1600))
                hh = ImageChops.difference(ca, cb).convert('L').histogram()
                rec[key + '_diff'] = round(sum(hh[24:]) / float(ca.width * ca.height), 4)
                tap(1700, 1600, 0.6)
        tap(*RAIL['engine'], 1.5)
        for _ in range(4):
            swipe(1600, 1600, 1600, 500, 280, 0.45)
        a = shot('t%02d_engine.png' % num)
        swipe(1600, 1600, 1600, 500, 280, 0.5)
        b2 = shot('t%02d_engine2.png' % num)
        ca, cb = a.crop((900, 200, 3200, 2000)), b2.crop((900, 200, 3200, 2000))
        hh = ImageChops.difference(ca, cb).convert('L').histogram()
        rec['engine_stable'] = round(sum(hh[24:]) / float(ca.width * ca.height), 4)
        tap(*RAIL['settings'], 1.5)
        shot('t%02d_settings.png' % num)
    rows.append(rec)
    print(rec, flush=True)

# 恢复 21
reset()
if open_picker():
    select_theme(21)
    close_picker()
reset(); tap(*RAIL['chat'], 1.2)

cols = ['n', 'id', 'picked', 'closed', 'bg', 'delta', 'btns', 'one_line', 'ctx_diff', 'cost_diff', 'engine_stable', 'err']
with io.open(OUT + r'\report11.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
print('DONE report11.tsv', flush=True)
