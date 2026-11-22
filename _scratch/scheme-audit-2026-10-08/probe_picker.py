# 探针自检：确认「设置页滑到底 → 点选择主题」是否真的打开了选择器
import os
import subprocess
import time

from PIL import Image

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'


def sh(*a):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=60).stdout.decode('utf-8', 'ignore')


def shot(name):
    p = os.path.join(OUT, name)
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', p], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(p).convert('RGB')


def probe(img, tag):
    px = img.load()
    pts = {'rail(80,1200)': (80, 1200), 'corner(300,300)': (300, 300), 'center(1600,1500)': (1600, 1500),
           'left_edge(950,1000)': (950, 1000), 'top_center(1600,120)': (1600, 120)}
    print(tag, {k: '#%02X%02X%02X' % px[x, y] for k, (x, y) in pts.items()})


sh('am', 'start', '-n', 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity')
time.sleep(5)
sh('input', 'tap', '80', '765')
time.sleep(2.5)
probe(shot('_p1_settings.png'), '设置页(未滚动)')
for _ in range(6):
    sh('input', 'swipe', '1600', '1700', '1600', '600', '280')
    time.sleep(0.5)
probe(shot('_p2_bottom.png'), '设置页(滑到底)')
sh('input', 'tap', '3026', '1338')
time.sleep(2.5)
probe(shot('_p3_after_tap.png'), '点选择主题后')
sh('input', 'keyevent', '4')
time.sleep(1.2)
probe(shot('_p4_after_back.png'), 'BACK 之后')
print('截图：_p1_settings / _p2_bottom / _p3_after_tap / _p4_after_back')
