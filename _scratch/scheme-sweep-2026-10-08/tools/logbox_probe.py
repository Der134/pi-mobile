# -*- coding: utf-8 -*-
"""在稿里定位「引擎日志」代码块底色：找下半区最长的**单色横条**（宽 > 700px）。"""
import pi
from collections import Counter

for n in (4, 5, 6, 7, 8, 10, 11, 12, 13, 15, 16, 19, 21):
    s = pi.spec(n)
    r = pi.render('%s_tablet_wide_engine.png' % s['id'])
    px = r.load()
    best = []
    for y in range(480, 780, 4):
        # 该行最长的同色连续段
        x0 = 0
        run_len = 0
        run_col = None
        cur = px[0, y]
        cur_start = 0
        for x in range(1, r.width):
            c = px[x, y]
            if max(abs(c[i] - cur[i]) for i in range(3)) > 3:
                if x - cur_start > run_len:
                    run_len = x - cur_start
                    run_col = cur
                cur = c
                cur_start = x
        if r.width - cur_start > run_len:
            run_len = r.width - cur_start
            run_col = cur
        if run_len > 700:
            best.append((y, run_len, '#%02X%02X%02X' % run_col))
    # 取出现次数最多的颜色
    c = Counter(b[2] for b in best)
    top = c.most_common(3)
    print('%02d %-13s 稿长横条底色 top: %s   (行数 %d)' % (n, s['id'], top, len(best)))
