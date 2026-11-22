# -*- coding: utf-8 -*-
"""PY5：按**修正口径（稿按 sRGB 直读）**重判「缺失 vs 存在」——
对每个候选主题的缺失主色，在真机图内搜同族块（Δ≤40）并比占比；同时给出两种口径下的真机最佳匹配 Δ。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\py5.txt'

CASES = [('skeuomorphic', '482810'), ('bento', '0050D8'), ('neubrutalism', 'F8D830'),
         ('flat', '0088E8'), ('dimensional', '0060F0'), ('memphis', 'F8C848'),
         ('vaporwave', '000080'), ('aurora', '004040')]


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def share_and_best(im, target, tol=12, search=40):
    """返回 (target 占比, 同族(Δ≤search)占比, 同族众数色, 众数色 Δ)。"""
    w, hh = im.size
    tot = same = 0
    cnt = {}
    for y in range(0, hh, 3):
        for x in range(0, w, 3):
            tot += 1
            c = im.getpixel((x, y))
            if dist(c, target) <= tol:
                same += 1
            if dist(c, target) <= search:
                k = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
                cnt[k] = cnt.get(k, 0) + 1
    if not cnt:
        return same / tot, 0.0, None, None
    best = max(cnt.items(), key=lambda kv: kv[1])[0]
    return same / tot, sum(cnt.values()) / tot, best, dist(best, target)


L = ['=== PY5 修正口径（稿按 sRGB 直读）下的「缺失 vs 存在」重判 ===',
     '%-13s %-8s %-10s %-10s %-11s %-9s %6s' % ('theme', '稿色', '稿占比', '真机同族占比', '真机众数色', '（旧P3口径）', 'Δ新')]
for tid, hexs in CASES:
    rp = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    sp = os.path.join(SHOTS, 'a13g_%s_engine.png' % tid)
    if not (os.path.exists(rp) and os.path.exists(sp)):
        L.append('%-13s 缺图' % tid)
        continue
    dev = Image.open(sp).convert('RGB')
    target = tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))
    # 修正口径：稿当 sRGB 直读
    ren_s = Image.open(rp).convert('RGB')
    share, same_share, best, dnew = share_and_best(ren_s, target)
    # 旧口径对照（P3→sRGB 后的稿）
    ren_p = p3_to_srgb(rp).convert('RGB')
    share_old, same_old, best_old, dold = share_and_best(ren_p, target)
    verdict = '存在（同族 Δ≤40）' if same_share > 0.01 else '**真机无同族块**'
    L.append('%-13s %-8s %7.1f%%   %8.1f%%   %-11s %8s %6s  %s' % (
        tid, '#' + hexs, share * 100, same_share * 100, h(best) if best else '—',
        ('Δ%.0f' % dold) if dold is not None else '—', ('%.0f' % dnew) if dnew is not None else '—', verdict))
    L.append('        · 旧口径（P3→sRGB）下稿占比 %.1f%%、真机同族占比 %.1f%%（%s）' % (
        share_old * 100, same_old * 100, ('Δ%.0f 的最佳匹配 %s' % (dold, h(best_old))) if best_old else '无'))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2600])
