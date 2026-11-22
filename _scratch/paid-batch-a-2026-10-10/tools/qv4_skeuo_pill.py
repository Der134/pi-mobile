# ruff: noqa
"""QV4：skeuomorphic 稿标题药丸（ANALOG STUDIO VU）填充/边框取色（sRGB 直读）。"""
from PIL import Image  # pyright: ignore[reportMissingImports]

ren = Image.open(r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\skeuomorphic_tablet_wide_engine.png').convert('RGB')
px = ren.load()


def hx(c):
    return '#%02X%02X%02X' % c


print('稿：标题药丸横剖面 y=35，x=20..450 step 10')
for x in range(20, 451, 10):
    print('   x=%4d %s' % (x, hx(px[x, 35])))
print('稿：标题药丸纵剖面 x=250，y=18..60')
for y in range(18, 61, 2):
    print('   y=%4d %s' % (y, hx(px[250, y])))
print('稿：药丸内文字区域众数（x=230..430, y=25..48）')
from collections import Counter
cnt = Counter()
for y in range(25, 49):
    for x in range(230, 431):
        cnt[px[x, y]] += 1
print('   ', [(hx(c), n) for c, n in cnt.most_common(6)])

# 设备 v1.2.34 标题药丸区域
import sys
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa  # pyright: ignore[reportMissingImports]
dev = p3_to_srgb(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\qv1_skeuomorphic_engine.png').convert('RGB')
dpx = dev.load()
print('设备 v1.2.34：药丸横剖面 y=150，x=250..1250 step 50')
for x in range(250, 1251, 50):
    print('   x=%4d %s' % (x, hx(dpx[x, 150])))
print('设备：药丸纵剖面 x=600，y=120..200')
for y in range(120, 201, 4):
    print('   y=%4d %s' % (y, hx(dpx[600, y])))
