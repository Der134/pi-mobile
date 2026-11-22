# ruff: noqa
"""QQ6：vaporwave engine 缺失色明细 + 全布局缺失明细（正确管线）。"""
import sys
from PIL import Image  # pyright: ignore[reportMissingImports]

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa  # pyright: ignore[reportMissingImports]

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
Q = 8


def hist(im, q=Q):
    small = im.resize((min(im.width, 640), min(im.height, 640))).convert('RGB')
    px = small.get_flattened_data() if hasattr(small, 'get_flattened_data') else small.getdata()
    h = {}
    for r, g, b in px:
        k = (r // q * q, g // q * q, b // q * q)
        h[k] = h.get(k, 0) + 1
    tot = sum(h.values())
    return [(k, v / tot) for k, v in sorted(h.items(), key=lambda x: -x[1])]


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def detail(tid, layout, devf, renf):
    ren = Image.open('%s\\%s' % (REN, renf)).convert('RGB')
    dev = p3_to_srgb('%s\\%s' % (SHOTS, devf))
    rh = [(c, s) for c, s in hist(ren) if s >= 0.01][:8]
    dh = hist(dev)
    print('== %s/%s ==' % (tid, layout))
    for c, s in rh:
        best = min((dist(c, c2), c2) for c2, _ in dh[:60])
        mark = 'OK ' if best[0] <= 10 else 'MISS'
        print('   %s #%02X%02X%02X %4.0f%% -> nearest #%02X%02X%02X Δ=%.0f' % (
            mark, c[0], c[1], c[2], s * 100, best[1][0], best[1][1], best[1][2], best[0]))


for tid, lay, devf, renf in [
        ('vaporwave', 'engine', 'a13g_vaporwave_engine.png', 'vaporwave_tablet_wide_engine.png'),
        ('vaporwave', '4pane', 'a13f_vaporwave_4pane.png', 'vaporwave_tablet_wide_4pane.png'),
        ('organic', 'engine', 'a13g_organic_engine.png', 'organic_tablet_wide_engine.png'),
        ('aurora', 'engine', 'a13g_aurora_engine.png', 'aurora_tablet_wide_engine.png'),
        ('memphis', 'engine', 'a13g_memphis_engine.png', 'memphis_tablet_wide_engine.png')]:
    detail(tid, lay, devf, renf)
