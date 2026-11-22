# ruff: noqa
"""QQ5（正确管线重算）：稿**直读** vs 真机 P3→sRGB 下的三布局覆盖率 + 缺失色清单。

背景：v1.2.31 的 qb6/qb7 把稿也做了 P3→sRGB（稿本为 sRGB）⇒ 覆盖率与「缺失大色块」是伪值。
本脚本是 qb7 的正确口径版本（唯一差异：render 不做转换）。
"""
import io
from collections import Counter
from PIL import Image  # pyright: ignore[reportMissingImports]
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa  # pyright: ignore[reportMissingImports]

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qq5.txt'
ALL = ['bento', 'swiss', 'glass', 'neubrutalism', 'exaggerated', 'flat', 'dimensional', 'softui',
       'oled', 'hero', 'feature', 'story', 'executive', 'dense', 'organic', 'memphis',
       'vaporwave', 'aurora', 'brutalism', 'skeuomorphic', 'pipoc', 'pipog']
WIDE = {'bento', 'neubrutalism', 'flat', 'dimensional', 'dense', 'organic', 'memphis', 'vaporwave',
        'aurora', 'skeuomorphic'}
Q = 8


def hist(im, q=Q):
    px = im.resize((min(im.width, 640), min(im.height, 640))).convert('RGB').getdata()
    h = {}
    for r, g, b in px:
        k = (r // q * q, g // q * q, b // q * q)
        h[k] = h.get(k, 0) + 1
    tot = sum(h.values())
    return [(k, v / tot) for k, v in sorted(h.items(), key=lambda x: -x[1])]


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def cover(dev_path, ren_path):
    import os
    if not (os.path.exists(dev_path) and os.path.exists(ren_path)):
        return None, []
    ren = Image.open(ren_path).convert('RGB')       # 稿：sRGB 直读（关键修正）
    dev = p3_to_srgb(dev_path)                      # 真机：P3→sRGB
    rh = [(c, s) for c, s in hist(ren) if s >= 0.01][:8]
    dh = hist(dev)
    hit = miss = 0.0
    missing = []
    for c, s in rh:
        if any(dist(c, c2) <= 10 for c2, _ in dh[:60]):
            hit += s
        else:
            miss += s
            missing.append(('#%02X%02X%02X' % c, round(s * 100)))
    return hit / max(1e-9, hit + miss), missing


L = ['=== QQ5 正确管线（稿直读 / 真机 P3→sRGB）三布局覆盖率 ===',
     '%-13s %-8s %-8s %-9s %s' % ('theme', '4pane', 'engine', 'portrait', '缺失主色(竖屏)')]
rows = {}
for tid in ALL:
    a = cover('%s\\a13f_%s_4pane.png' % (SHOTS, tid), '%s\\%s_tablet_wide_4pane.png' % (REN, tid)) if tid in WIDE else (None, [])
    b = cover('%s\\a13g_%s_engine.png' % (SHOTS, tid), '%s\\%s_tablet_wide_engine.png' % (REN, tid)) if tid in WIDE else (None, [])
    c = cover('%s\\a13p_%s_portrait.png' % (SHOTS, tid), '%s\\%s_tablet_portrait.png' % (REN, tid))
    rows[tid] = (a[0], b[0], c[0] if c else None)
    L.append('%-13s %-8s %-8s %-9s %s' % (
        tid,
        ('%.0f%%' % (a[0] * 100)) if a and a[0] is not None else '—',
        ('%.0f%%' % (b[0] * 100)) if b and b[0] is not None else '—',
        ('%.0f%%' % (c[0] * 100)) if c and c[0] is not None else 'n/a',
        ' '.join('%s(%d%%)' % m for m in c[1][:3]) if c and c[1] else '—'))
low = [t for t, v in rows.items() if any(x is not None and x < 0.9 for x in v)]
all3 = [t for t, v in rows.items() if all(x is not None and x < 0.9 for x in v)]
vals = [x for v in rows.values() for x in v if x is not None]
L.append('')
L.append('全 <90%% 的主题：%s' % (low or '无'))
L.append('三布局均 <90%%：%s' % (all3 or '无'))
L.append('样本 %d 项；中位 %.0f%%；最低 %.0f%%' % (len(vals), sorted(vals)[len(vals) // 2] * 100, min(vals) * 100))

# bento engine 缺失色明细
if rows.get('bento'):
    detail = cover('%s\\a13g_bento_engine.png' % SHOTS, '%s\\bento_tablet_wide_engine.png' % REN)
    L.append('')
    L.append('bento engine 缺失明细：%s' % (detail[1] or '无'))

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L))
