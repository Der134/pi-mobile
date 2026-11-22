# -*- coding: utf-8 -*-
"""PA25（A13 抽样·第二张平板布局的配色覆盖）：真机 `a13e_<id>_engine.png` ↔ 稿 `<id>_tablet_wide_engine.png`。
指标与 PA20 一致（布局无关的主色覆盖率）。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa: E402

SHOTS = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots'
RENDERS = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa25.txt'
Q = 8
MIN_SHARE = 0.01
TOPN = 8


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


def main(ids):
    lines = ['=== PA25 A13 抽样·第二布局（tablet_wide_engine）配色覆盖 ===',
             '%-13s %5s %9s %7s  缺失主色' % ('theme', '主色数', '覆盖率', '真机主色')]
    rows = []
    for tid in ids:
        dp = os.path.join(SHOTS, 'a13e_%s_engine.png' % tid)
        rp = os.path.join(RENDERS, '%s_tablet_wide_engine.png' % tid)
        if not (os.path.exists(dp) and os.path.exists(rp)):
            lines.append('%-13s 缺图' % tid)
            continue
        ren = p3_to_srgb(rp)
        dev = Image.open(dp).convert('RGB')
        rh = [(c, s) for c, s in hist(ren) if s >= MIN_SHARE][:TOPN]
        dh = hist(dev)
        hit = miss = 0.0
        missing = []
        for c, s in rh:
            if any(dist(c, c2) <= 10 for c2, _ in dh[:60]):
                hit += s
            else:
                miss += s
                missing.append('#%02X%02X%02X(%.0f%%)' % (c[0], c[1], c[2], s * 100))
        rows.append((tid, len(rh), hit / max(1e-9, hit + miss), missing))
        lines.append('%-13s %5d %8.0f%% %7d  %s' % (tid, len(rh), rows[-1][2] * 100, len(dh),
                                                    ' '.join(missing[:4]) if missing else '—'))
    if rows:
        covs = sorted(r[2] for r in rows)
        lines.append('')
        lines.append('覆盖率：中位 %.0f%%；最低 %.0f%%（%s）；最高 %.0f%%（%s）；样本 %d 套' % (
            covs[len(covs) // 2] * 100, covs[0] * 100, min(rows, key=lambda r: r[2])[0],
            covs[-1] * 100, max(rows, key=lambda r: r[2])[0], len(rows)))
        bad = [r for r in rows if r[2] < 0.9]
        lines.append('覆盖率 <90%%：%s' % (['%s(%.0f%%)' % (b[0], b[2] * 100) for b in bad] or '无'))
    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
    print('WROTE', OUT)


if __name__ == '__main__':
    main(sys.argv[1:] or ['bento', 'swiss', 'glass', 'neubrutalism', 'exaggerated', 'flat', 'dimensional',
                          'softui', 'oled', 'hero', 'feature', 'story', 'executive', 'dense', 'organic',
                          'memphis', 'vaporwave', 'aurora', 'brutalism', 'skeuomorphic', 'pipoc', 'pipog'])
