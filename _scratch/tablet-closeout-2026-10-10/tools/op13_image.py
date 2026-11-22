# -*- coding: utf-8 -*-
"""OP13：补验 F5 图片渲染（导入图片会话 → 目视图片块）→ 清理。"""
import time

import tp
import pi
import w2_walkthrough as W

COMPOSER_PORT = (1163, 3017)
RAIL_CHAT = (95, 616)
RAIL_SESSIONS = (95, 463)


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


tp.log('=== OP13 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
pi.tap(*RAIL_CHAT, 1.6)
pi.tap(*COMPOSER_PORT, 1.3)
pi.sh('input', 'text', '/import%s/sdcard/Download/img2.jsonl' % '%s')
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(4.5)
W.shot('op13_01_imported')
# 向上滚，找图片块
for i in range(3):
    pi.swipe(1068, 900, 1068, 2200, 300, 1.2)
    img, p = tp.shot('op13_02_scroll%d' % i)
    tp.log('scroll%d nonwhite=%s' % (i, pi.nonwhite(img)))
tp.log('done')
