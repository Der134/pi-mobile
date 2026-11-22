# -*- coding: utf-8 -*-
"""V3：工具卡徽标取证 —— 选中含工具卡会话后切到聊天页抓图。"""
import time

import tp
import pi
import r2_themes as R


def rail(label):
    xml = pi.dump('v3_rail')
    for nd in pi.clickables(xml):
        d = R.norm(nd.get('content-desc')).strip()
        w, h = nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


tp.log('=== V3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
pi.rotate('landscape')
rail('会话')
xml = pi.dump('v3_sessions')
opened = False
for nd in pi.clickables(xml):
    d = R.norm(nd.get('content-desc')) + R.norm(nd.get('text'))
    if 'Use the bash tool' in d:
        pi.tap(nd['cx'], nd['cy'], 2.5)
        tp.log('opened: %r' % d[:50])
        opened = True
        break
if opened:
    rail('聊天')
    img, p = tp.shot('post_toolcard_21b')
    tp.log('shot=%s size=%s focus=%s' % (p, img.size, pi.focused().split('/')[-1]))
