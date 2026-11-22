# -*- coding: utf-8 -*-
"""标定④：把主题卡区域裁出来落盘（供人眼复核），并输出卡内色块行的真实位置。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402
from PIL import Image  # noqa: E402

S = os.path.join(rh.REG, 'shots')


def crop(tag, box, out):
    img = Image.open(os.path.join(S, tag)).convert('RGB')
    c = img.crop(box)
    p = os.path.join(S, out)
    c.save(p)
    print('裁图 %s %s → %s' % (tag, box, p))
    # 找色块行：卡内 y 偏移 +30..+140 内，首个「左侧 ≥3 段长度 20±8 且颜色彼此不同」的行
    px = c.load()
    W, H = c.size
    best = None
    for y in range(20, min(H - 1, 150)):
        row = [px[x, y] for x in range(5, min(W - 5, 400))]
        segs, cur = [], [row[0]]
        for cc in row[1:]:
            if max(abs(cc[k] - cur[-1][k]) for k in range(3)) <= 12:
                cur.append(cc)
            else:
                segs.append(cur)
                cur = [cc]
        segs.append(cur)
        cand = [s for s in segs if 12 <= len(s) <= 34]
        if len(cand) >= 3:
            meds = [tuple(sorted(cc[k] for cc in s)[len(s) // 2] for k in range(3)) for s in cand[:5]]
            uniq = len(set(meds))
            if uniq >= 2:
                best = (y, [(len(s), '#%02X%02X%02X' % m) for s, m in zip(cand[:5], meds)])
                break
    print('  色块行候选 = %s' % (best,))


if __name__ == '__main__':
    crop('th_sheet_s0.png', (303, 753, 1056, 958), 'crop_card01.png')
    crop('th_sheet_s1.png', (303, 2890, 1056, 3100), 'crop_card21.png')
    crop('th_sheet_s1.png', (1081, 2890, 1833, 3095), 'crop_card22.png')
