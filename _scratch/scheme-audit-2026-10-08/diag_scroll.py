# 诊断：选择器网格滚动参数（哪种 swipe 真的滚动了卡片网格）
import os
import subprocess
import time

from PIL import Image

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'


def sh(*a):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=90).stdout.decode('utf-8', 'ignore')


def shot(n):
    p = os.path.join(OUT, n)
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', p], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(p).convert('RGB')


def cards(img):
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
    out = []
    for y0, y1 in rows:
        if y1 - y0 < 70:
            continue
        out.append(((y0 + y1) // 2,))
    return [r[0] for r in out]


sh('am', 'force-stop', PKG); time.sleep(1)
sh('am', 'start', '-n', PKG + '/com.pipocket.pipocket.MainActivity'); time.sleep(8.5)
sh('input', 'tap', '80', '765'); time.sleep(1.8)
for _ in range(6):
    sh('input', 'swipe', '1600', '1700', '1600', '600', '260'); time.sleep(0.45)
sh('input', 'tap', '3026', '1338'); time.sleep(2.4)
base = cards(shot('_s0.png'))
print('初始行中心:', base)

for tag, args in (('A 快滑(1600,1900→500,300ms)', ('1600', '1900', '1600', '500', '300')),
                  ('B 慢滑(1600,1800→600,700ms)', ('1600', '1800', '1600', '600', '700')),
                  ('C 靠上起滑(1500,1500→300,900ms)', ('1500', '1500', '300', '900'))):
    sh('input', 'swipe', *args)
    time.sleep(1.2)
    now = cards(shot('_s_%s.png' % tag[0]))
    print(tag, '→ 行中心:', now)

sh('input', 'keyevent', '4'); time.sleep(1)
print('（诊断结束，已 BACK 关闭选择器）')
