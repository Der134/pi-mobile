# -*- coding: utf-8 -*-
"""页头第 2 行（模型键 / 思考关 / 上下文 / 金额 / 条数）逐段底色扫描：稿 vs 真机。

目的：判定「上下文 0%」在稿里是否也是胶囊（真机看起来是纯文本）。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image      # noqa: E402
import pi                  # noqa: E402

r4 = pi.render('flat_tablet_wide_4pane.png')
dev = Image.open(r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2\wide_4pane.png').convert('RGB')
OFF = 31
S = 2.5


def segs(img, y0, y1, x0, x1, label):
    """按列判断“是否有底色”（非白且非文字深色）→ 连续段。"""
    px = img.load()
    cols = []
    for x in range(x0, x1):
        vals = [px[x, y][:3] for y in range(y0, y1)]
        # 底色像素：不是近白，也不是深色文字
        bgish = [c for c in vals if min(c) < 252 and sum(c) > 3 * 120]
        cols.append(len(bgish) / float(len(vals)))
    runs, s = [], None
    for i, v in enumerate(cols):
        on = v > 0.35
        if on and s is None:
            s = i
        elif not on and s is not None:
            if i - s > 6:
                runs.append((x0 + s, x0 + i - 1))
            s = None
    if s is not None:
        runs.append((x0 + s, x1 - 1))
    print('-- %s 底色段（%d 段）' % (label, len(runs)))
    for a, b in runs:
        c = pi.med(img, (a + b) // 2, (y0 + y1) // 2, 3)
        print('   x=%d..%d w=%d 中位色=%s' % (a, b, b - a + 1, pi.hexs(c)))


# 稿：第 2 行 y≈52..70，聊天栏 x 361..975
segs(r4, 52, 70, 361, 980, '稿 06 4pane 行2')
# 真机：同区（dp×2.5 + 偏移）
dy0, dy1 = int((52 + OFF) * S), int((70 + OFF) * S)
segs(dev, dy0, dy1, int(361 * S), int(980 * S), '真机 06 4pane 行2')
