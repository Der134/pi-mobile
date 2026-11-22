# -*- coding: utf-8 -*-
"""跨套审计（精确）：读「4pane 右栏最后一键（停止引擎）」与「wide_engine 运行卡最后一键（强制重启）」
的文字 ink 颜色，与该套令牌的 accent / error / text 比对，判定设计体系里哪个键是危险色。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image      # noqa: E402
import pi                  # noqa: E402

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
ROWS = [(5, 'exaggerated'), (6, 'flat'), (7, 'dimensional'), (8, 'softui'), (9, 'oled'),
        (10, 'hero'), (11, 'feature'), (12, 'story'), (13, 'executive'), (14, 'dense'),
        (15, 'organic'), (16, 'memphis'), (17, 'vaporwave'), (18, 'aurora'), (19, 'brutalism'),
        (20, 'skeuomorphic'), (21, 'pipoc'), (22, 'pipog')]


def text_ink(img, box, bg_thr=200):
    """取 box 内“文字像素”（明显暗于白底或明显有彩）的中位色。"""
    sub = img.crop(box)
    px = sub.load()
    vals = []
    for x in range(sub.width):
        for y in range(sub.height):
            c = px[x, y][:3]
            if max(c) < bg_thr or (max(c) - min(c)) > 40:
                vals.append(c)
    if not vals:
        return None, 0
    vals.sort(key=lambda c: sum(c))
    return vals[len(vals) // 2], len(vals)


def name_of(c, spec):
    if c is None:
        return '—'
    best, bd = '?', 999
    for k in ('accent', 'accentStrong', 'error', 'text', 'text2', 'text3', 'ok', 'warn'):
        v = spec.get(k)
        if not v:
            continue
        d = pi.dmax(c, v)
        if d < bd:
            bd, best = d, k
    return '%s(Δ%d)' % (best, bd)


print('| 套 | 4pane 最后一键 ink | 判为 | wide_engine 最后一键 ink | 判为 |')
print('|---|---|---|---|---|')
for n, sid in ROWS:
    s = pi.spec(n)
    f4 = os.path.join(REND, '%s_tablet_wide_4pane.png' % sid)
    fe = os.path.join(REND, '%s_tablet_wide_engine.png' % sid)
    c4 = text_ink(Image.open(f4).convert('RGB'), (1010, 808, 1255, 838))[0] if os.path.exists(f4) else None
    ce = text_ink(Image.open(fe).convert('RGB'), (1130, 197, 1250, 220))[0] if os.path.exists(fe) else None
    print('| %02d %s | %s | %s | %s | %s |' % (n, sid, pi.hexs(c4), name_of(c4, s),
                                              pi.hexs(ce), name_of(ce, s)))
