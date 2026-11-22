# -*- coding: utf-8 -*-
"""W3：资源页（F4）双方向走查 —— 设置 → 扩展与技能 → 「查看 →」。"""
import time

import tp
import pi
import w2_walkthrough as W


def resource(orient):
    pi.rotate(orient)
    W.fresh_app()
    W.tap_label('设置', maxarea=400 * 400)
    W.tap_label('扩展与技能', region=(100, 200, 1000, 2300), maxarea=900 * 220)
    ok, box = W.tap_label('资源', region=(700, 200, 2400, 2400))
    tp.log('%s 资源入口 -> %s %s' % (orient, ok, box))
    if ok:
        W.shot('w3_%s_resources' % orient[:4])
    return ok


if __name__ == '__main__':
    tp.log('=== W3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    resource('landscape')
    resource('portrait')
    pi.rotate('landscape')
    W.fresh_app()
    tp.log('done')
