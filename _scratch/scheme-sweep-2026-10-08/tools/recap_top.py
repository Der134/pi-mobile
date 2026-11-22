# -*- coding: utf-8 -*-
"""补抓「滚到顶」的引擎页（横向 + 竖向）—— 上一轮抓图保留了页面滚动位置，导致与稿的
顶部带（遥测条 / KPI 卡）错位比对。

用法：python recap_top.py <NN> [phase]
产出：<NN>-<id>/<phase>/{wide_engine_top,portrait_top}.png
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pi                      # noqa: E402

N = int(sys.argv[1])
PHASE = sys.argv[2] if len(sys.argv) > 2 else 'r2'
D = pi.outdir(N) + os.sep + PHASE
os.makedirs(D, exist_ok=True)
TAG = os.path.relpath(D, pi.OUT)


def rail_tap(label, wait=1.6):
    xml = pi.dump('rail_top')
    for n in pi.clickables(xml):
        d = (n.get('content-desc') or '').strip()
        w, h = n['box'][2] - n['box'][0], n['box'][3] - n['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(n['cx'], n['cy'], wait)
            return True
    print('!! rail 未找到 %s' % label)
    return False


def to_top(times=4):
    """向下滑（内容下移 = 回顶）。"""
    for _ in range(times):
        pi.swipe(1600, 600, 1600, 1900, 220, 0.6)


def main():
    pi.awake_foreground()
    pi.rotate('landscape')
    rail_tap('聊天')
    img = pi.shot('wide_4pane.png', tag=TAG)
    print('wide_4pane %s nonwhite=%.4f' % (img.size, pi.nonwhite(img)))
    rail_tap('引擎', 2.0)
    to_top()
    img = pi.shot('wide_engine_top.png', tag=TAG)
    print('wide_engine_top %s nonwhite=%.4f' % (img.size, pi.nonwhite(img)))
    if pi.rotate('portrait') != pi.PORT:
        print('!! 竖屏失败')
        return 1
    rail_tap('引擎', 2.0)
    for _ in range(4):
        pi.swipe(1068, 500, 1068, 1500, 220, 0.6)
    img = pi.shot('portrait_top.png', tag=TAG)
    print('portrait_top %s nonwhite=%.4f' % (img.size, pi.nonwhite(img)))
    pi.rotate('landscape')
    print('DONE')
    return 0


if __name__ == '__main__':
    sys.exit(main())
