# 主题选择器「按卡片底色 ↔ 22 套 canvas 令牌」精确定位并选套（自带双重校验）
#   ① 选卡依据：卡片内部底色 ≈ 目标主题 canvas（各套差异明显，深浅主题尤其）
#   ② 选后校验：切到聊天页取样页面底，与目标 canvas 比对（Δ 小才判定成功）
import io
import os
import re
import statistics
import subprocess
import sys
import time
from PIL import Image, ImageChops

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'
SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
RAIL = {'engine': (80, 330), 'chat': (80, 625), 'settings': (80, 765)}
PICK = (3026, 1338)

# ---- 22 套令牌：canvas + 主题号 ----
s = io.open(SPEC, encoding='utf-8').read()
TOK = {}
for b in re.split(r'\n\s*PiThemeSpec\(', s)[1:]:
    mid = re.search(r"id:\s*'([a-z0-9]+)'", b)
    mnum = re.search(r'num:\s*(\d+)', b)
    mcanvas = re.search(r'\bcanvas:\s*0x([0-9A-Fa-f]{8})', b)
    if not (mid and mnum and mcanvas):
        continue
    h = mcanvas.group(1)
    TOK[int(mnum.group(1))] = (mid.group(1), (int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16)))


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


def detect_boxes(img):
    """返回卡片矩形（x1,y1,x2,y2）：先按行找浅色带，再按列找浅色块。"""
    g = img.convert('L'); w, h = g.size; p = g.load()
    xs = list(range(1000, min(w, 3160), 40))
    rows, cur = [], None
    for y in range(280, h - 120, 6):
        frac = sum(1 for x in xs if p[x, y] > 230) / float(len(xs))
        if frac > 0.45:
            cur = [y, y] if cur is None else [cur[0], y]
        elif cur:
            rows.append(tuple(cur)); cur = None
    if cur:
        rows.append(tuple(cur))
    boxes = []
    for y0, y1 in rows:
        if y1 - y0 < 90:
            continue
        ym = (y0 + y1) // 2
        c2, cols = None, []
        for x in range(960, min(w, 3180), 8):
            if p[x, ym] > 230:
                c2 = [x, x] if c2 is None else [c2[0], x]
            else:
                if c2 and c2[1] - c2[0] > 250:
                    cols.append(tuple(c2))
                c2 = None
        if c2 and c2[1] - c2[0] > 250:
            cols.append(tuple(c2))
        for x0, x1 in cols:
            boxes.append((x0, y0, x1, y1))
    boxes.sort(key=lambda b: ((b[1] + b[3]) // 2 // 40, b[0]))
    return boxes


def card_color(img, box):
    x0, y0, x1, y1 = box
    return med(img, x0 + 30, (y0 + y1) // 2, 5)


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


def select_theme(num):
    """选中第 num 套：按卡片底色匹配 canvas；滚遍网格直到命中。"""
    seen_boxes = []
    for scr in range(4):
        img = shot('_grid_%d.png' % scr)
        boxes = detect_boxes(img)
        target = TOK[num][1]
        best, bestd = None, 10 ** 9
        for b in boxes:
            c = card_color(img, b)
            d = max(abs(c[i] - target[i]) for i in range(3))
            if d < bestd:
                bestd, best = d, b
        seen_boxes.append((bestd, best))
        print('   scr%d: %d boxes, 最佳 Δ%d' % (scr, len(boxes), bestd), flush=True)
        if bestd <= 24 and best:
            cx, cy = (best[0] + best[2]) // 2, (best[1] + best[3]) // 2
            tap(cx, cy, 1.4)
            return True
        swipe(1600, 1700, 1600, 700, 300, 0.9)
    return False


targets = [int(x) for x in sys.argv[1:]] or [17, 18, 19, 20, 21, 22]
rows = []
for num in targets:
    rec = {'n': num, 'id': TOK[num][0]}
    reset()
    if not open_picker():
        rec['err'] = 'picker-fail'; rows.append(rec); print(rec, flush=True); continue
    rec['picked'] = select_theme(num)
    rec['closed'] = close_picker()
    tap(*RAIL['chat'], 1.6)
    chat = shot('t%02d_chat.png' % num)
    got = med(chat, 200, 1200, 6)
    want = TOK[num][1]
    rec['bg'] = '#%02X%02X%02X' % got
    rec['bg_delta'] = max(abs(got[i] - want[i]) for i in range(3))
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
    tap(*RAIL['engine'], 1.6)
    for _ in range(4):
        swipe(1600, 1600, 1600, 500, 280, 0.45)
    a = shot('t%02d_engine.png' % num)
    swipe(1600, 1600, 1600, 500, 280, 0.5)
    b2 = shot('t%02d_engine2.png' % num)
    ca, cb = a.crop((900, 200, 3200, 2000)), b2.crop((900, 200, 3200, 2000))
    hh = ImageChops.difference(ca, cb).convert('L').histogram()
    rec['engine_stable'] = round(sum(hh[24:]) / float(ca.width * ca.height), 4)
    tap(*RAIL['settings'], 1.6)
    shot('t%02d_settings.png' % num)
    rows.append(rec)
    print(rec, flush=True)

# 恢复 21
reset()
if open_picker():
    select_theme(21)
    close_picker()
reset()

cols = ['n', 'id', 'picked', 'closed', 'bg', 'bg_delta', 'btns', 'one_line', 'ctx_diff', 'cost_diff', 'engine_stable', 'err']
with io.open(OUT + r'\report9.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
print('DONE report9.tsv', flush=True)
