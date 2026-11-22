# -*- coding: utf-8 -*-
"""核验「引擎日志/代码块底色」：真机取最大单色横条，与稿同法取样对比。

用法：python verify_logbox.py <NN> [<NN> ...]     （设备需已切到该主题；脚本自己抓图不需要）
"""
import io
import os
import sys
from collections import Counter

from PIL import Image

import pi


def strip_color(img, y0, y1, min_ratio=0.6, step=4):
    """在 y0..y1 找「最长的同色横条」并返回出现最多的颜色。"""
    px = img.load()
    hits = Counter()
    for y in range(y0, y1, step):
        cur = px[10, y]
        start = 10
        best = (0, None)
        for x in range(10, img.width, 2):
            c = px[x, y]
            if max(abs(c[i] - cur[i]) for i in range(3)) > 3:
                if x - start > best[0]:
                    best = (x - start, cur)
                cur = c
                start = x
        if img.width - start > best[0]:
            best = (img.width - start, cur)
        if best[0] > img.width * min_ratio:
            hits['#%02X%02X%02X' % best[1]] += 1
    return hits.most_common(2)


def run(nums):
    for n in nums:
        s = pi.spec(n)
        r = pi.render('%s_tablet_wide_engine.png' % s['id'])
        p = os.path.join(pi.outdir(n), 'check', 'wide_engine.png')
        if not os.path.exists(p):
            print('%02d %-13s 无 check 抓图' % (n, s['id']))
            continue
        d = Image.open(p).convert('RGB')
        # 稿：下半区；真机：同样的相对位置（内容列已归一化后取 0.5–0.95 高度）
        rc = strip_color(r, int(r.height * .55), int(r.height * .95))
        dc = strip_color(d, int(d.height * .55), int(d.height * .95))
        print('%02d %-13s 稿=%s | 真机=%s' % (n, s['id'], rc, dc))


if __name__ == '__main__':
    run([int(a) for a in sys.argv[1:]] or list(range(4, 23)))
