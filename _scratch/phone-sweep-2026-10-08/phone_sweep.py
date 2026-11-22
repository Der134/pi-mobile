# 手机（PMA110 1440x3168）巡检：补测主题 17–22 + 手机端「表头一行化 / 上下文气泡 / 金额气泡」验证
# 手机坐标均为此前标定值（FACT，见 _scratch/ui-fix-2026-10-08/README 与 MEMORY）
import io
import os
import re
import subprocess
import sys
import time
from PIL import Image, ImageChops

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '3B1647011PA00000'
PKG = 'com.pipocket.pipoc'
OUT = r'F:\workspace\pi-mobile\_scratch\phone-sweep-2026-10-08'
os.makedirs(OUT, exist_ok=True)

NAV = {'engine': (180, 3040), 'chat': (900, 3040), 'settings': (1260, 3040)}
NAV_APPEARANCE = (260, 2329)
PICK_BTN = (1060, 900)
PICK_CLOSE = (1312, 530)


def sh(*a):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=90).stdout.decode('utf-8', 'ignore')


def tap(x, y, w=1.3):
    sh('input', 'tap', str(int(x)), str(int(y))); time.sleep(w)


def swipe(x1, y1, x2, y2, ms=350, w=0.7):
    sh('input', 'swipe', str(x1), str(y1), str(x2), str(y2), str(ms)); time.sleep(w)


def shot(n):
    p = os.path.join(OUT, n)
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', p], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(p).convert('RGB')


def px(img, x, y):
    return img.load()[int(x), int(y)]


def dimmed(img):
    """手机选择器打开时底部导航被压暗（正常为浅色）。"""
    return sum(px(img, 720, 3130)) < 600


def detect_cards(img):
    g = img.convert('L'); w, h = g.size; p = g.load()
    xs = list(range(120, w - 120, 30))
    rows, cur = [], None
    for y in range(200, h - 320, 5):
        frac = sum(1 for x in xs if p[x, y] > 235) / float(len(xs))
        if frac > 0.45:
            cur = [y, y] if cur is None else [cur[0], y]
        elif cur:
            rows.append(tuple(cur)); cur = None
    if cur:
        rows.append(tuple(cur))
    cards = []
    for y0, y1 in rows:
        if y1 - y0 < 90:
            continue
        ym = (y0 + y1) // 2
        c2, cols = None, []
        for x in range(60, w - 60, 8):
            if p[x, ym] > 235:
                c2 = [x, x] if c2 is None else [c2[0], x]
            else:
                if c2 and c2[1] - c2[0] > 300:
                    cols.append(tuple(c2))
                c2 = None
        if c2 and c2[1] - c2[0] > 300:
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


def reset():
    sh('am', 'force-stop', PKG); time.sleep(0.7)
    sh('am', 'start', '-n', PKG + '/com.pipocket.pipocket.MainActivity'); time.sleep(8.0)


def open_picker():
    tap(*NAV['settings'], 1.6)
    tap(*NAV_APPEARANCE, 1.6)
    tap(*PICK_BTN, 2.0)
    return dimmed(shot('_pk.png'))


def close_picker():
    for _ in range(3):
        tap(*PICK_CLOSE, 0.9)
        if not dimmed(shot('_cl.png')):
            return True
        sh('input', 'keyevent', '4'); time.sleep(0.8)
    return False


targets = [int(x) for x in sys.argv[1:]] or [17, 18, 19, 20, 21, 22]
# 手机选择器网格（FACT：此前标定 + 行距 400/列距 682 推算）
GRID_POST_SWIPE = {13: (376, 1224), 14: (1058, 1224), 15: (376, 1624), 16: (1058, 1624),
                   17: (376, 2024), 18: (1058, 2024), 19: (376, 2424), 20: (1058, 2424),
                   21: (376, 2820), 22: (1058, 2820)}
rows = []
for nth in targets:
    rec = {'n': nth}
    reset()
    if not open_picker():
        rec['err'] = 'picker-fail'; rows.append(rec); print(rec, flush=True); continue
    if nth >= 13:
        swipe(720, 2200, 720, 700, 500, 1.1)
        cx, cy = GRID_POST_SWIPE[nth]
        rec['mode'] = 'fixed-grid'
    else:
        cards = detect_cards(shot('_g0.png'))
        if len(cards) < nth:
            rec['err'] = 'cards-%d' % len(cards); close_picker(); rows.append(rec); print(rec, flush=True); continue
        cx, cy = cards[nth - 1]
        rec['mode'] = 'detected'
    tap(cx, cy, 1.4)
    rec['closed'] = close_picker()
    tap(*NAV['chat'], 1.5)
    chat = shot('t%02d_chat.png' % nth)
    rec['chip'] = '#%02X%02X%02X' % px(chat, 400, 262)          # 手机模型键（第 2 行最左）
    btns = [b for b in dump_btns() if 150 < b[1] < 420]
    ys = sorted((b[1], b[3]) for b in btns)
    rec['btns'] = len(ys)
    rec['one_line'] = bool(ys) and (max(a for a, _ in ys) < min(b for _, b in ys) + 16)
    row = sorted(btns, key=lambda b: b[0])
    for idx, key in ((2, 'ctx'), (3, 'cost')):
        if len(row) > idx:
            b = row[idx]
            tap((b[0] + b[2]) // 2, (b[1] + b[3]) // 2, 1.3)
            rec[key + '_diff'] = diff_box(chat, shot('t%02d_%s.png' % (nth, key)), (0, 150, 1440, 2200))
            tap(700, 1500, 0.6)
    tap(*NAV['engine'], 1.5)
    for _ in range(4):
        swipe(720, 2200, 720, 700, 300, 0.45)
    a = shot('t%02d_engine.png' % nth)
    swipe(720, 2200, 720, 700, 300, 0.5)
    rec['engine_stable'] = diff_box(a, shot('t%02d_engine2.png' % nth), (0, 150, 1440, 2900))
    tap(*NAV['settings'], 1.5)
    shot('t%02d_settings.png' % nth)
    rows.append(rec)
    print(rec, flush=True)

reset()
cols = ['n', 'cards_screen0', 'cards_total', 'closed', 'chip', 'btns', 'one_line', 'ctx_diff', 'cost_diff', 'engine_stable', 'err']
with io.open(OUT + r'\report_phone.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
print('DONE report_phone.tsv', flush=True)
