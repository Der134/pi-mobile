# v8：点卡后按「颜色指纹 ↔ 22 套令牌表」识别当前主题（不依赖卡片顺序），覆盖 17–22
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

# ---- 解析 22 套令牌（canvas / card / accent） ----
s = io.open(SPEC, encoding='utf-8').read()
TOK = {}
for b in re.split(r'\n\s*PiThemeSpec\(', s)[1:]:
    m = re.search(r"id:\s*'([a-z0-9]+)'", b)
    if not m:
        continue

    def col(k):
        mm = re.search(r'\b%s:\s*(?:const\s+)?Color\(0x([0-9A-Fa-f]{8})\)' % k, b) or re.search(r'\b%s:\s*0x([0-9A-Fa-f]{8})' % k, b)
        return None if not mm else (int(mm.group(1)[2:4], 16), int(mm.group(1)[4:6], 16), int(mm.group(1)[6:8], 16))

    TOK[m.group(1)] = (col('canvas'), col('card'), col('accent'))


def sh(*a):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=90).stdout.decode('utf-8', 'ignore')


def tap(x, y, w=1.4):
    sh('input', 'tap', str(int(x)), str(int(y))); time.sleep(w)


def swipe(x1, y1, x2, y2, ms=400, w=0.8):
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


def dimmed(img):
    return sum(img.load()[1600, 120]) < 600


def reset():
    sh('am', 'force-stop', PKG); time.sleep(0.8)
    sh('am', 'start', '-n', PKG + '/com.pipocket.pipocket.MainActivity'); time.sleep(8.5)


def detect_cards(img):
    g = img.convert('L'); w, h = g.size; p = g.load()
    xs = list(range(1050, min(w, 3150), 40))
    rows, cur = [], None
    for y in range(280, h - 120, 6):
        frac = sum(1 for x in xs if p[x, y] > 235) / float(len(xs))
        if frac > 0.5:
            cur = [y, y] if cur is None else [cur[0], y]
        elif cur:
            rows.append(tuple(cur)); cur = None
    if cur:
        rows.append(tuple(cur))
    cards = []
    for y0, y1 in rows:
        if y1 - y0 < 50:
            continue
        ym = (y0 + y1) // 2
        c2, cols = None, []
        for x in range(1000, min(w, 3180), 8):
            if p[x, ym] > 235:
                c2 = [x, x] if c2 is None else [c2[0], x]
            else:
                if c2 and c2[1] - c2[0] > 180:
                    cols.append(tuple(c2))
                c2 = None
        if c2 and c2[1] - c2[0] > 180:
            cols.append(tuple(c2))
        for x0, x1 in cols:
            cards.append(((x0 + x1) // 2, ym))
    cards.sort(key=lambda c: (c[1] // 40, c[0]))
    return cards


def fingerprint(chat):
    """三取样点：页面底（会话栏空白）、引擎栏卡底、模型键实底。"""
    return med(chat, 200, 1200), med(chat, 2900, 700), med(chat, 1100, 275)


def identify(fp):
    bg, pane, chip = fp
    best = []
    for tid, (canvas, card, accent) in TOK.items():
        if not (canvas and card and accent):
            continue
        d = (max(abs(bg[i] - canvas[i]) for i in range(3))
             + max(abs(pane[i] - card[i]) for i in range(3))
             + max(abs(chip[i] - accent[i]) for i in range(3)))
        best.append((d, tid))
    best.sort()
    return best[:3]


results = []
done = set()
reset()
for attempt in range(14):                     # 依次点候选卡，识别到的主题入集
    tap(*RAIL['settings'], 1.6)
    for _ in range(6):
        swipe(1600, 1700, 1600, 600, 260, 0.45)
    tap(*PICK, 2.3)
    if not dimmed(shot('_pk8.png')):
        print('picker-fail @', attempt, flush=True)
        reset(); continue
    # 滚到最底，取最后 2 行（4 张卡）；每次尝试点其中一张
    for _ in range(3):
        swipe(1600, 1900, 1600, 500, 400, 0.9)
    cards = detect_cards(shot('_gb8.png'))
    byrow = {}
    for (x, y) in cards:
        byrow.setdefault(y // 60, []).append((x, y))
    seq = [xy for k in sorted(byrow.keys())[-2:] for xy in sorted(byrow[k])]
    if not seq:
        print('no-card @', attempt, flush=True)
        sh('input', 'keyevent', '4'); reset(); continue
    idx = attempt % len(seq)
    cx, cy = seq[idx]
    tap(cx, cy, 1.5)
    sh('input', 'keyevent', '4'); time.sleep(1.0)
    if dimmed(shot('_cl8.png')):
        sh('input', 'keyevent', '4'); time.sleep(0.8)
    tap(*RAIL['chat'], 1.5)
    chat = shot('v8_%02d_chat.png' % attempt)
    fp = fingerprint(chat)
    top = identify(fp)
    results.append((attempt, idx, '#%02X%02X%02X' % fp[0], '#%02X%02X%02X' % fp[1], '#%02X%02X%02X' % fp[2],
                    top[0][1], top[0][0], top[1][1] if len(top) > 1 else '-'))
    done.add(top[0][1])
    print('attempt %2d card#%d bg=%s pane=%s chip=%s → 最匹配 %s (Δ%d)  次选 %s' % results[-1], flush=True)

print('识别到的主题集合:', sorted(done), '共 %d' % len(done))
reset(); tap(*RAIL['chat'], 1.2)
