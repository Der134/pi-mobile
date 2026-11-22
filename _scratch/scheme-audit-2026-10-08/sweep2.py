# 全 22 套方案 × 5 检查点自动审计（像素/边界驱动，不依赖 dump 文本）
# 检查点：
#   ① 表头一行化：第 2 行按键的 y 区间是否重叠（dump 的 Button bounds） + 按键数量
#   ② 上下文气泡：点上下文键后画面出现“贴键下方”的新内容块（像素差 + 区域位置判定）
#   ③ 金额气泡：同上
#   ④ 引擎页可滚到底：连续滑动后画面稳定（无新内容）
#   ⑤ 设置页可达：截图存档（人工/后续复核）
# 输出：report.tsv + 每套方案截图（chat/engine/settings）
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

# 已标定坐标（FACT，见 _scratch/pixel-2026-10-08/README.md 与本轮截图）
RAIL = {'engine': (80, 330), 'chat': (80, 625), 'settings': (80, 765)}
NAV_APPEARANCE = (560, 1790)
PICK_BTN = (2972, 1366)          # 「选择主题」
PICK_CLOSE = (2326, 266)         # ✕


def sh(*a, timeout=60):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=timeout).stdout.decode('utf-8', 'ignore')


def tap(x, y, wait=1.5):
    sh('input', 'tap', str(int(x)), str(int(y)))
    time.sleep(wait)


def swipe(x1, y1, x2, y2, ms=350, wait=0.8):
    sh('input', 'swipe', str(x1), str(y1), str(x2), str(y2), str(ms))
    time.sleep(wait)


def shot(path):
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', path], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(path).convert('RGB')


def dump_buttons():
    sh('uiautomator', 'dump', '/sdcard/ui.xml')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/ui.xml', OUT + r'\ui.xml'], capture_output=True)
    xml = io.open(OUT + r'\ui.xml', encoding='utf-8', errors='ignore').read()
    out = []
    for m in re.finditer(r'class="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        cls = m.group(1)
        x1, y1, x2, y2 = map(int, m.groups()[1:])
        out.append((cls, x1, y1, x2, y2))
    return out


def diff_ratio(a, b, box=None):
    if box:
        a = a.crop(box)
        b = b.crop(box)
    d = ImageChops.difference(a, b).convert('L')
    hist = d.histogram()
    changed = sum(hist[24:])
    total = a.width * a.height
    return changed / float(total)


def detect_cards(img):
    """自动检测选择器里的卡片中心（浅色块），返回按行/列排序的中心点。"""
    g = img.convert('L')
    w, h = g.size
    px = g.load()
    xs = range(1000, min(w, 3150), 30)
    rows = []
    for y in range(260, h - 120, 6):
        frac = sum(1 for x in xs if px[x, y] > 238) / float(len(list(xs)))
        rows.append((y, frac))
    segs = []
    cur = None
    for y, f in rows:
        if f > 0.45:
            cur = [y, y] if cur is None else [cur[0], y]
        elif cur:
            segs.append(tuple(cur))
            cur = None
    if cur:
        segs.append(tuple(cur))
    cards = []
    for y0, y1 in segs:
        if y1 - y0 < 60:
            continue
        ym = (y0 + y1) // 2
        cur2 = None
        cols = []
        for x in range(950, min(w, 3180), 8):
            if px[x, ym] > 238:
                cur2 = [x, x] if cur2 is None else [cur2[0], x]
            else:
                if cur2 and cur2[1] - cur2[0] > 150:
                    cols.append(tuple(cur2))
                cur2 = None
        if cur2 and cur2[1] - cur2[0] > 150:
            cols.append(tuple(cur2))
        for x0, x1 in cols:
            cards.append(((x0 + x1) // 2, ym))
    cards.sort(key=lambda c: (c[1] // 40, c[0]))
    return cards


def open_picker():
    tap(*RAIL['settings'], wait=2.2)
    tap(*NAV_APPEARANCE, wait=1.8)
    tap(*PICK_BTN, wait=2.4)
    img = shot(OUT + r'\_picker_probe.png')
    # 选择器打开时画面中部会是浅色卡片网格；用卡片检测判定
    return len(detect_cards(img)) >= 2


def collect_theme_cards():
    """滚动着收集全部卡片中心（用于 22 套）。"""
    all_cards = []
    seen = set()
    for scr in range(4):
        img = shot(OUT + r'\_grid_%d.png' % scr)
        cards = detect_cards(img)
        print('  screen %d: %d cards' % (scr, len(cards)), flush=True)
        for c in cards:
            key = (c[0] // 60, c[1] // 60)
            if key in seen:
                continue
            seen.add(key)
            all_cards.append(c)
        swipe(1600, 1700, 1600, 900, 400, 1.2)
    return all_cards


rows = []
print('== 打开选择器并采集卡片网格 ==', flush=True)
if not open_picker():
    print('选择器未打开，终止', flush=True)
    raise SystemExit(1)
cards = collect_theme_cards()
print('共检测到 %d 张卡片' % len(cards), flush=True)

# 回到顶部重新开始（选择器内向下滚动后需回顶）
for _ in range(4):
    swipe(1600, 900, 1600, 1700, 400, 0.5)

theme_no = 0
for c in cards:
    theme_no += 1
    if theme_no > 22:
        break
    rec = {'n': theme_no}
    tap(c[0], c[1], 1.8)
    tap(*PICK_CLOSE, 1.2)
    # ① chat 表头
    tap(*RAIL['chat'], 1.8)
    before = shot(OUT + r'\t%02d_chat.png' % theme_no)
    btns = [b for b in dump_buttons() if b[0].endswith('Button') and 180 < b[2] < 430]
    ys = sorted((b[2], b[4]) for b in btns)
    rec['row2_btns'] = len(ys)
    rec['one_line'] = bool(ys) and (max(a for a, _ in ys) < min(b for _, b in ys) + 14)
    # ② 上下文气泡（该行按键按 x 排序，第 3 个 = 上下文）
    if len(ys) >= 3:
        row_btns = sorted(btns, key=lambda b: b[1])
        b = row_btns[2]
        cx, cy = (b[1] + b[3]) // 2, (b[2] + b[4]) // 2
        tap(cx, cy, 1.6)
        after = shot(OUT + r'\t%02d_ctxbubble.png' % theme_no)
        rec['ctx_bubble_diff'] = round(diff_ratio(before, after, (900, 180, 3200, 1500)), 4)
        tap(1700, 1500, 0.8)
    if len(ys) >= 4:
        row_btns = sorted(btns, key=lambda b: b[1])
        b = row_btns[3]
        cx, cy = (b[1] + b[3]) // 2, (b[2] + b[4]) // 2
        tap(cx, cy, 1.6)
        after2 = shot(OUT + r'\t%02d_costbubble.png' % theme_no)
        rec['cost_bubble_diff'] = round(diff_ratio(before, after2, (900, 180, 3200, 1500)), 4)
        tap(1700, 1500, 0.8)
    # ④ 引擎页到底
    tap(*RAIL['engine'], 2.0)
    for _ in range(4):
        swipe(1600, 1600, 1600, 500, 350, 0.5)
    a = shot(OUT + r'\t%02d_engine.png' % theme_no)
    swipe(1600, 1600, 1600, 500, 350, 0.6)
    b = shot(OUT + r'\t%02d_engine2.png' % theme_no)
    rec['engine_bottom_stable'] = round(diff_ratio(a, b), 4)
    # ⑤ 设置页
    tap(*RAIL['settings'], 2.0)
    shot(OUT + r'\t%02d_settings.png' % theme_no)
    rows.append(rec)
    print(rec, flush=True)

# 恢复 21 PiPoC
tap(*RAIL['settings'], 1.5)
tap(*NAV_APPEARANCE, 1.5)
tap(*PICK_BTN, 2.0)
for _ in range(4):
    swipe(1600, 900, 1600, 1700, 400, 0.6)
cards2 = detect_cards(shot(OUT + r'\_restore_probe.png'))
if len(cards2) >= 21:
    tap(cards2[20][0], cards2[20][1], 1.5)
tap(*PICK_CLOSE, 1.0)

cols = ['n', 'row2_btns', 'one_line', 'ctx_bubble_diff', 'cost_bubble_diff', 'engine_bottom_stable']
with io.open(OUT + r'\report.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
print('DONE', OUT + r'\report.tsv', flush=True)
