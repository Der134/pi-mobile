# 补 17/18/20/22：选择器滚到底后按固定网格点卡（深色卡也能点），选后按 canvas 颜色校验，失败则微调重试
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

s = io.open(SPEC, encoding='utf-8').read()
TOK = {}
for b in re.split(r'\n\s*PiThemeSpec\(', s)[1:]:
    mid = re.search(r"id:\s*'([a-z0-9]+)'", b)
    mn = re.search(r'num:\s*(\d+)', b)
    mc = re.search(r'\bcanvas:\s*0x([0-9A-Fa-f]{8})', b)
    if mid and mn and mc:
        h = mc.group(1)
        TOK[int(mn.group(1))] = (mid.group(1), (int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16)))

# 滚到底后的网格（FACT：21≈(1218,1838)、22≈(1982,1838)，行距≈210，两列 x≈1218/1982）
GRID = {17: (1218, 1418), 18: (1982, 1418), 19: (1218, 1628), 20: (1982, 1628),
        21: (1218, 1838), 22: (1982, 1838)}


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


def open_picker_bottom():
    tap(*RAIL['settings'], 1.8)
    for _ in range(6):
        swipe(1600, 1700, 1600, 600, 260, 0.45)
    tap(*PICK, 2.4)
    if not dimmed(shot('_pk.png')):
        return False
    for _ in range(3):
        swipe(1600, 1900, 1600, 500, 420, 0.9)
    return True


def close_picker():
    for _ in range(3):
        sh('input', 'keyevent', '4'); time.sleep(0.9)
        if not dimmed(shot('_cl.png')):
            return True
    return False


def try_theme(num):
    """返回 (成功?, 实测 bg, Δ)"""
    want = TOK[num][1]
    base = GRID[num]
    for attempt, dy in enumerate((0, -40, -80, 40, -120)):
        reset()
        if not open_picker_bottom():
            return False, None, -1
        tap(base[0], base[1] + dy, 1.3)
        close_picker()
        tap(*RAIL['chat'], 1.5)
        chat = shot('t%02d_chat.png' % num)
        got = med(chat, 200, 1200)
        d = max(abs(got[i] - want[i]) for i in range(3))
        if d <= 20:
            return True, got, d
        # 未命中：继续下一个偏移（重新打开选择器）
    return False, got, d


rows = []
for num in [int(x) for x in sys.argv[1:]] or [17, 18, 20, 22]:
    rec = {'n': num, 'id': TOK[num][0]}
    ok, got, d = try_theme(num)
    rec['picked'] = ok
    rec['bg'] = '#%02X%02X%02X' % got if got else '-'
    rec['delta'] = d
    if ok:
        chat = Image.open(os.path.join(OUT, 't%02d_chat.png' % num)).convert('RGB')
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
if open_picker_bottom():
    tap(*GRID[21], 1.3)
    close_picker()
reset(); tap(*RAIL['chat'], 1.2)

with io.open(OUT + r'\report10.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('n\tid\tpicked\tbg\tdelta\tbtns\tone_line\tctx_diff\tcost_diff\tengine_stable\n')
    for r in rows:
        f.write('\t'.join(str(r.get(c, '')) for c in ['n', 'id', 'picked', 'bg', 'delta', 'btns', 'one_line', 'ctx_diff', 'cost_diff', 'engine_stable']) + '\n')
print('DONE report10.tsv', flush=True)
