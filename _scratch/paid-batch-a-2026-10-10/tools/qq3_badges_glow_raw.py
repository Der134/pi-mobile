# ruff: noqa
"""QQ3 正确管线复核（render raw）：① 04/15 徽标专色；② aurora 卡缘发光。"""
import sys
from PIL import Image  # pyright: ignore[reportMissingImports]

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'


def h(c):
    return '#%02X%02X%02X' % c


def dominant(im, box, q=8):
    x0, y0, x1, y1 = box
    cnt = {}
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = im.getpixel((x, y))
            k = (c[0] // q * q, c[1] // q * q, c[2] // q * q)
            cnt[k] = cnt.get(k, 0) + 1
    return sorted(cnt.items(), key=lambda kv: -kv[1])[:4]


print('===== (1) 04/15 徽标（render 直读）=====')
for tid in ('neubrutalism', 'organic', 'pipoc', 'swiss'):
    im = Image.open('%s\\%s_tablet_wide_4pane.png' % (R, tid)).convert('RGB')
    print('=== %s ===' % tid)
    for name, box in [('pi logo', (20, 16, 50, 44)), ('status badge', (1148, 22, 1200, 40)),
                      ('model chip', (380, 56, 560, 76)), ('tool badge', (610, 380, 760, 400))]:
        print('  %-12s %s' % (name, [(h(c), n) for c, n in dominant(im, box)]))

print()
print('===== (2) aurora 卡缘发光（render 直读）=====')
im = Image.open('%s\\aurora_tablet_wide_4pane.png' % R).convert('RGB')
px = im.load()


def scan(label, pts):
    print('==', label)
    for (x, y) in pts:
        print('   (%4d,%4d) %s' % (x, y, h(px[x, y])))


scan('session card 1 (hi) edges', [(330, 150), (335, 155), (325, 210), (200, 212), (200, 215), (320, 155), (340, 160)])
scan('thinking card bottom edge', [(660, 405), (660, 410), (400, 408), (900, 408)])
scan('MCP tool card edges', [(660, 500), (660, 505), (960, 445), (965, 445)])
scan('green primary button bottom', [(1120, 702), (1120, 706), (1000, 700), (1250, 700)])
scan('telemetry card edges', [(1130, 500), (1130, 505), (975, 470), (1275, 470)])
scan('canvas samples', [(660, 620), (660, 640), (300, 640), (1000, 620)])
