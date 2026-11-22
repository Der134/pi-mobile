# 识别平板当前风格（按 accent 区分）并抓「聊天右栏 / 引擎页 / 设置页」与该套渲染图并排
import io
import os
import re
import statistics
import subprocess
import time
from PIL import Image, ImageDraw

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
OUT = r'F:\workspace\pi-mobile\_scratch\per-style-2026-10-08'
REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
os.makedirs(OUT, exist_ok=True)
RAIL = {'engine': (80, 330), 'chat': (80, 625), 'settings': (80, 765)}

# 解析 22 套：num / id / canvas / accent / card
s = io.open(SPEC, encoding='utf-8').read()
TOK = {}
for b in re.split(r'\n\s*PiThemeSpec\(', s)[1:]:
    mi = re.search(r"id:\s*'([a-z0-9]+)'", b)
    mn = re.search(r'num:\s*(\d+)', b)
    if not (mi and mn):
        continue

    def col(k):
        m = re.search(r'\b%s:\s*(?:const\s+)?Color\(0x([0-9A-Fa-f]{8})\)' % k, b) or re.search(r'\b%s:\s*0x([0-9A-Fa-f]{8})' % k, b)
        return None if not m else (int(m.group(1)[2:4], 16), int(m.group(1)[4:6], 16), int(m.group(1)[6:8], 16))

    TOK[int(mn.group(1))] = (mi.group(1), col('canvas'), col('accent'), col('card'))


def sh(*a):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=90).stdout.decode('utf-8', 'ignore')


def tap(x, y, w=2.0):
    sh('input', 'tap', str(int(x)), str(int(y))); time.sleep(w)


def shot(n):
    p = os.path.join(OUT, n)
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', p], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(p).convert('RGB')


def med(img, cx, cy, r=5):
    px = img.load()
    v = [px[x, y] for x in range(int(cx - r), int(cx + r + 1)) for y in range(int(cy - r), int(cy + r + 1))]
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


def d(a, b):
    return -1 if (a is None or b is None) else max(abs(a[i] - b[i]) for i in range(3))


tap(*RAIL['chat'], 1.6)
chat = shot('chat.png')
tap(*RAIL['engine'], 2.0)
eng = shot('engine.png')
tap(*RAIL['settings'], 2.0)
st = shot('settings.png')
tap(*RAIL['chat'], 1.2)

# 识别：模型键实底 = accent；会话栏底 ≈ 主题 pane/canvas
acc = med(chat, 1100, 275)
bg = med(chat, 200, 1200)
best = sorted(((d(acc, a) + min(d(bg, c), d(bg, k)) if c and k else 9999, n, i) for n, (i, c, a, k) in TOK.items()))[:3]
print('识别（accent 优先）:', [(f'Δ{dd}', f'{n:02d} {i}') for dd, n, i in best])
num, tid = best[0][1], best[0][2]

panes = []
rp = os.path.join(REND, '%s_tablet_wide_4pane.png' % tid)
re_ = os.path.join(REND, '%s_tablet_wide_engine.png' % tid)
if os.path.exists(rp):
    panes.append(('chat-pane', Image.open(rp), chat, (975, 320, 1280, 854), (2437, 800, 3200, 2136)))
if os.path.exists(re_):
    panes.append(('engine', Image.open(re_), eng, (0, 0, 1280, 854), (0, 0, 3200, 2136)))
ps = os.path.join(REND, '%s_phone_portrait_settings.png' % tid)
if os.path.exists(ps):
    panes.append(('settings(手机稿为基准)', Image.open(ps), st, (0, 0, 360, 792), (0, 0, 1440, 3168)))

H = 560
tiles = []
for tag, r, dv, rbox, dbox in panes:
    rc = r.crop(rbox); dc = dv.crop(dbox)
    tiles.append((tag, rc.resize((int(rc.width * H / rc.height), H)), dc.resize((int(dc.width * H / dc.height), H))))
W = sum(t[1].width + t[2].width + 30 for t in tiles)
c = Image.new('RGB', (W, H + 30), (255, 255, 255)); dr = ImageDraw.Draw(c); x = 0
for tag, r, dv in tiles:
    dr.text((x + 4, 6), 'RENDER ' + tag, fill=(200, 0, 0)); dr.text((x + r.width + 20, 6), 'DEVICE(%02d %s)' % (num, tid), fill=(0, 0, 200))
    c.paste(r, (x, 26)); c.paste(dv, (x + r.width + 16, 26)); x += r.width + dv.width + 30
c.save(os.path.join(OUT, 'per_style_cmp.png'))
print('saved', c.size, '识别为', num, tid)
