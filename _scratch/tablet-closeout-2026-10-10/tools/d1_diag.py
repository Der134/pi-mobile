# -*- coding: utf-8 -*-
"""D1：受控诊断 —— 每步打印 focus / 截图尺寸 / 当前主题名，定位 App 何时退出。"""
import time

import tp
import pi


def st(tag):
    img, p = tp.shot('d1_%s' % tag)
    tp.log('%-22s focus=%r size=%s nonwhite=%s' % (tag, pi.focused().split()[-1] if pi.focused() else '',
                                                   img.size, pi.nonwhite(img)))
    return img


def theme_name():
    xml = pi.dump('d1_theme')
    for node in pi.nodes(xml):
        d = ((node.get('content-desc') or '') + (node.get('text') or '')).replace('&#10;', ' ')
        if 'App 主题' in d:
            return d.strip()
    return ''


tp.log('=== D1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
tp.log('awake=%s' % pi.awake_foreground())
st('01_foreground')
pi.rotate('landscape')
st('02_landscape')
pi.tap(95, 772, 1.8)
st('03_settings')
tp.log('theme=%r' % theme_name()[:60])
pi.sh('input', 'keyevent', '4')
time.sleep(1.2)
st('04_back_chat')
tp.log('done')
