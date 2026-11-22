# 22 套巡检 v4：每套前硬重启 App（消除状态漂移）+ 选择器开/关双向校验
import io
import os
import re
import subprocess
import time
from PIL import Image, ImageChops

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'
os.makedirs(OUT, exist_ok=True)

RAIL = {'engine': (80, 330), 'chat': (80, 625), 'settings': (80, 765)}
PICK = (3026, 1338)      # 设置页滑到底后「选择主题」（FACT 实测）


def sh(*a, timeout=90):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=timeout).stdout.decode('utf-8', 'ignore')


def tap(x, y, w=1.4):
    sh('input', 'tap', str(int(x)), str(int(y)))
    time.sleep(w)


def swipe(x1, y1, x2, y2, ms=300, w=0.55):
    sh('input', 'swipe', str(x1), str(y1), str(x2), str(y2), str(ms))
    time.sleep(w)


def shot(name):
    p = os.path.join(OUT, name)
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', p], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(p).convert('RGB')


def px(img, x, y):
    return img.load()[int(x), int(y)]


def dimmed(img):
    return sum(px(img, 1600, 120)) < 600


def reset_app():
    sh('am', 'force-stop', PKG)
    time.sleep(0.7)
    sh('am', 'start', '-n', PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(8.5)


def open_picker():
    tap(*RAIL['settings'], 1.8)
    for _ in range(6):
        swipe(1600, 1700, 1600, 600, 260, 0.45)
    for _ in range(2):
        tap(*PICK, 2.2)
        if dimmed(shot('_pk.png')):
            return True
    return False


def close_picker():
    for _ in range(3):
        sh('input', 'keyevent', '4')
        time.sleep(0.9)
        if not dimmed(shot('_cl.png')):
            return True
    return False


def detect_cards(img):
    g = img.convert('L')
    w, h = g.size
    p = g.load()
    xs = list(range(1050, min(w, 3150), 40))
    rows, cur = [], None
    for y in range(300, h - 150, 6):
        frac = sum(1 for x in xs if p[x, y] > 235) / float(len(xs))
        if frac > 0.5:
            cur = [y, y] if cur is None else [cur[0], y]
        elif cur:
            rows.append(tuple(cur)); cur = None
    if cur:
        rows.append(tuple(cur))
    cards = []
    for y0, y1 in rows:
        if y1 - y0 < 70:
            continue
        ym = (y0 + y1) // 2
        c2, cols = None, []
        for x in range(1000, min(w, 3180), 8):
            if p[x, ym] > 235:
                c2 = [x, x] if c2 is None else [c2[0], x]
            else:
                if c2 and c2[1] - c2[0] > 200:
                    cols.append(tuple(c2))
                c2 = None
        if c2 and c2[1] - c2[0] > 200:
            cols.append(tuple(c2))
        for x0, x1 in cols:
            cards.append(((x0 + x1) // 2, ym))
    cards.sort(key=lambda c: (c[1] // 40, c[0]))
    return cards


def dump_btns():
    sh('uiautomator', 'dump', '/sdcard/ui.xml')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/ui.xml', OUT + r'\ui.xml'], capture_output=True)
    xml = io.open(OUT + r'\ui.xml', encoding='utf-8', errors='ignore').read()
    out = []
    for m in re.finditer(r'class="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if m.group(1).endswith('Button'):
            x1, y1, x2, y2 = map(int, m.groups()[1:])
            out.append((x1, y1, x2, y2))
    return out


def diff_box(a, b, box):
    ca, cb = a.crop(box), b.crop(box)
    d = ImageChops.difference(ca, cb).convert('L').histogram()
    return round(sum(d[24:]) / float(ca.width * ca.height), 4)


rows = []
import sys
TARGETS = [int(x) for x in sys.argv[1:]] or list(range(1, 23))
for nth in TARGETS:
    rec = {'n': nth}
    reset_app()
    if not open_picker():
        rec['err'] = 'picker-fail'
        rows.append(rec); print(rec, flush=True); continue
    cards, need = [], nth
    for scr in range(6):
        c = detect_cards(shot('_g%d.png' % scr))
        keys = set((x // 80, y // 60) for x, y in cards)
        for x, y in c:
            k = (x // 80, y // 60)
            if k not in keys:
                keys.add(k)
                cards.append((x, y))
        if len(cards) >= need:
            break
        swipe(1600, 1700, 1600, 700, 300, 0.9)
    if len(cards) < need:
        rec['err'] = 'cards-only-%d' % len(cards)
        close_picker(); rows.append(rec); print(rec, flush=True); continue
    cx, cy = cards[need - 1]
    tap(cx, cy, 1.5)
    rec['closed'] = close_picker()
    tap(*RAIL['chat'], 1.6)
    chat = shot('t%02d_chat.png' % nth)
    rec['model_chip'] = '#%02X%02X%02X' % px(chat, 1100, 275)
    btns = [b for b in dump_btns() if 150 < b[1] < 470]
    ys = sorted((b[1], b[3]) for b in btns)
    rec['row2_btns'] = len(ys)
    rec['one_line'] = bool(ys) and (max(a for a, _ in ys) < min(b for _, b in ys) + 16)
    row = sorted(btns, key=lambda b: b[0])
    for idx, key in ((2, 'ctx'), (3, 'cost')):
        if len(row) > idx:
            b = row[idx]
            tap((b[0] + b[2]) // 2, (b[1] + b[3]) // 2, 1.4)
            rec[key + '_diff'] = diff_box(chat, shot('t%02d_%s.png' % (nth, key)), (900, 200, 3200, 1600))
            tap(1700, 1600, 0.6)
    tap(*RAIL['engine'], 1.6)
    for _ in range(4):
        swipe(1600, 1600, 1600, 500, 280, 0.45)
    a = shot('t%02d_engine.png' % nth)
    swipe(1600, 1600, 1600, 500, 280, 0.5)
    rec['engine_stable'] = diff_box(a, shot('t%02d_engine2.png' % nth), (900, 200, 3200, 2000))
    tap(*RAIL['settings'], 1.6)
    shot('t%02d_settings.png' % nth)
    rows.append(rec)
    print(rec, flush=True)

reset_app()
tap(*RAIL['chat'], 1.2)

cols = ['n', 'model_chip', 'closed', 'row2_btns', 'one_line', 'ctx_diff', 'cost_diff', 'engine_stable', 'err']
with io.open(OUT + r'\report5.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
print('DONE report4.tsv', flush=True)
