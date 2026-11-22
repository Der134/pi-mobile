# 22 套方案 × 5 检查点巡检 v3（本轮修正：滑到底取稳定坐标 + keyevent 4 关选择器 + 页面指纹断言 + 主题切换校验）
import io
import os
import re
import subprocess
import time
from PIL import Image, ImageChops

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'
os.makedirs(OUT, exist_ok=True)

RAIL = {'engine': (80, 330), 'chat': (80, 625), 'settings': (80, 765)}
PICK_AFTER_SCROLL = (3026, 1338)      # FACT：设置页滑到底后「选择主题」实测坐标


def sh(*a, timeout=60):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=timeout).stdout.decode('utf-8', 'ignore')


def tap(x, y, wait=1.4):
    sh('input', 'tap', str(int(x)), str(int(y)))
    time.sleep(wait)


def swipe(x1, y1, x2, y2, ms=320, wait=0.7):
    sh('input', 'swipe', str(x1), str(y1), str(x2), str(y2), str(ms))
    time.sleep(wait)


def shot(name):
    p = os.path.join(OUT, name)
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', p], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(p).convert('RGB')


def px(img, x, y):
    return img.load()[int(x), int(y)]


def is_dimmed(img):
    """模态选择器打开时整屏被压暗。
    实测（probe_picker.py）：正常顶栏 `#FAF9F5`（sum 744），选择器打开时 `#737270`（sum 345）。"""
    p = px(img, 1600, 120)
    return sum(p) < 600


def rail_active(img):
    """rail 选中项 = 主题浅底方块：在 x=80 列上找与 rail 底色差异最大的 y。"""
    base = px(img, 40, 1200)
    best, best_d = 0, -1
    for y in range(200, 1000, 6):
        c = px(img, 80, y)
        d = sum(abs(c[i] - base[i]) for i in range(3))
        if d > best_d:
            best_d, best = d, y
    return best


def diff_box(a, b, box):
    ca, cb = a.crop(box), b.crop(box)
    d = ImageChops.difference(ca, cb).convert('L').histogram()
    return round(sum(d[24:]) / float(ca.width * ca.height), 4)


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


def open_picker():
    tap(*RAIL['settings'], 2.0)
    for _ in range(6):
        swipe(1600, 1700, 1600, 600, 280, 0.5)
    tap(*PICK_AFTER_SCROLL, 2.4)
    img = shot('_pk_probe.png')
    return is_dimmed(img)


def close_picker():
    sh('input', 'keyevent', '4')
    time.sleep(1.0)


rows = []
for nth in range(1, 23):
    rec = {'n': nth}
    if not open_picker():
        rec['err'] = 'picker-fail'
        rows.append(rec)
        continue
    # 卡片网格：首屏 + 滚一屏
    cards = detect_cards(shot('_g0.png'))
    if nth > len(cards):
        swipe(1600, 1700, 1600, 700, 320, 1.0)
        rest = detect_cards(shot('_g1.png'))
        cards = cards + rest
    if nth > len(cards):
        rec['err'] = 'card-missing(%d)' % len(cards)
        close_picker()
        rows.append(rec)
        continue
    cx, cy = cards[nth - 1]
    tap(cx, cy, 1.6)
    close_picker()
    # ① chat 表头
    tap(*RAIL['chat'], 1.8)
    chat = shot('t%02d_chat.png' % nth)
    rec['rail_y'] = rail_active(chat)
    btns = [b for b in dump_btns() if 150 < b[1] < 460 and b[3] > 200]
    ys = sorted((b[1], b[3]) for b in btns)
    rec['row2_btns'] = len(ys)
    rec['one_line'] = bool(ys) and (max(a for a, _ in ys) < min(b for _, b in ys) + 16)
    # ② ③ 气泡（第 3/4 个按钮 = 上下文/金额）
    row = sorted(btns, key=lambda b: b[0])
    for idx, key in ((2, 'ctx'), (3, 'cost')):
        if len(row) > idx:
            b = row[idx]
            tap((b[0] + b[2]) // 2, (b[1] + b[3]) // 2, 1.5)
            after = shot('t%02d_%s.png' % (nth, key))
            rec[key + '_diff'] = diff_box(chat, after, (900, 200, 3200, 1600))
            tap(1700, 1600, 0.7)
    # ④ 引擎页到底
    tap(*RAIL['engine'], 1.8)
    for _ in range(4):
        swipe(1600, 1600, 1600, 500, 300, 0.5)
    a = shot('t%02d_engine.png' % nth)
    swipe(1600, 1600, 1600, 500, 300, 0.6)
    b = shot('t%02d_engine2.png' % nth)
    rec['engine_stable'] = diff_box(a, b, (900, 200, 3200, 2000))
    # ⑤ 设置页
    tap(*RAIL['settings'], 1.8)
    s = shot('t%02d_settings.png' % nth)
    rec['settings_rail_y'] = rail_active(s)
    rows.append(rec)
    print(rec, flush=True)

# 恢复 21
if open_picker():
    cards = detect_cards(shot('_gr.png'))
    if len(cards) < 21:
        swipe(1600, 1700, 1600, 700, 320, 1.0)
        cards = cards + detect_cards(shot('_gr2.png'))
    if len(cards) >= 21:
        tap(cards[20][0], cards[20][1], 1.5)
    close_picker()
tap(*RAIL['chat'], 1.5)

cols = ['n', 'rail_y', 'row2_btns', 'one_line', 'ctx_diff', 'cost_diff', 'engine_stable', 'settings_rail_y', 'err']
with io.open(OUT + r'\report3.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
print('DONE report3.tsv', flush=True)
