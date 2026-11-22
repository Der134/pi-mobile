# ruff: noqa
"""QQ4 精确取色：04 遥测三格 exact + 20 VU 面板渐变（render 直读）。"""
from collections import Counter
from PIL import Image  # pyright: ignore[reportMissingImports]

R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'


def top(im, box, n=4):
    x0, y0, x1, y1 = box
    cnt = Counter()
    for y in range(y0, y1):
        for x in range(x0, x1):
            cnt[im.getpixel((x, y))] += 1
    return cnt.most_common(n)


im = Image.open(R + r'\neubrutalism_tablet_wide_engine.png').convert('RGB')
print('04 telemetry cells:')
for name, box in [('cell1 yellow', (60, 40, 300, 80)), ('cell2 teal', (400, 40, 700, 80)),
                  ('cell3 magenta', (1000, 40, 1240, 80))]:
    print('  ', name, top(im, box, 3))

im2 = Image.open(R + r'\skeuomorphic_tablet_wide_engine.png').convert('RGB')
px = im2.load()
print('20 panel left edge x=30 y=18..180:')
prev = None
for y in range(18, 181):
    c = px[30, y]
    if c != prev:
        print('   y=%3d #%02X%02X%02X' % (y, c[0], c[1], c[2]))
        prev = c
print('20 panel top row y=22 :', ['#%02X%02X%02X' % px[x, 22] for x in range(30, 1251, 200)])
print('20 panel row y=110    :', ['#%02X%02X%02X' % px[x, 110] for x in range(30, 1251, 200)])
print('20 panel bottom y=176 :', ['#%02X%02X%02X' % px[x, 176] for x in range(30, 1251, 200)])
