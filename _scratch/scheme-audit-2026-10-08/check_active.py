# 对「当前已激活主题」做 5 项检查（不碰主题选择器；人工切主题后跑这个）
# 用法：python check_active.py <主题号> [<主题名>]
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
RAIL = {'engine': (80, 330), 'chat': (80, 625), 'settings': (80, 765)}
SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'

num = int(sys.argv[1]) if len(sys.argv) > 1 else 0
name = sys.argv[2] if len(sys.argv) > 2 else '?'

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


def swipe(x1, y1, x2, y2, ms=300, w=0.5):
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


def diff(a, b, box):
    ca, cb = a.crop(box), b.crop(box)
    h = ImageChops.difference(ca, cb).convert('L').histogram()
    return round(sum(h[24:]) / float(ca.width * ca.height), 4)


rec = {'n': num, 'expect': name, 'expect_id': TOK.get(num, ('?', None))[0] if num else '?'}
tap(*RAIL['chat'], 1.8)
chat = shot('act%02d_chat.png' % num) if num else shot('act_chat.png')
tagsuffix = ('%02d' % num) if num else ''
got = med(chat, 200, 1200)
want = TOK.get(num, (None, None))[1]
rec['bg'] = '#%02X%02X%02X' % got
rec['bg_delta'] = max(abs(got[i] - want[i]) for i in range(3)) if want else -1
btns = [b for b in dump_btns() if 150 < b[1] < 470]
ys = sorted((b[1], b[3]) for b in btns)
rec['btns'] = len(ys)
rec['one_line'] = bool(ys) and (max(a for a, _ in ys) < min(b for _, b in ys) + 16)
row = sorted(btns, key=lambda b: b[0])
for idx, key in ((2, 'ctx'), (3, 'cost')):
    if len(row) > idx:
        b = row[idx]
        tap((b[0] + b[2]) // 2, (b[1] + b[3]) // 2, 1.3)
        after = shot('act%s_%s.png' % (tagsuffix, key))
        rec[key + '_diff'] = diff(chat, after, (900, 200, 3200, 1600))
        tap(1700, 1600, 0.6)
tap(*RAIL['engine'], 1.6)
for _ in range(4):
    swipe(1600, 1600, 1600, 500)
a = shot('act%s_engine.png' % tagsuffix)
swipe(1600, 1600, 1600, 500)
rec['engine_stable'] = diff(a, shot('act%s_engine2.png' % tagsuffix), (900, 200, 3200, 2000))
tap(*RAIL['settings'], 1.6)
shot('act%s_settings.png' % tagsuffix)
print(rec, flush=True)
