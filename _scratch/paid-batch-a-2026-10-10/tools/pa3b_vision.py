# -*- coding: utf-8 -*-
"""PA3b：视觉附件（重试）—— 在 MIUI 文件选择器里按文件名找 pa3pic.png（含滚动），附着后发纯 ASCII 提示词。"""
import time

import tp
import pi

OK_BTN = (2152, 1838)
CANCEL_BTN = (1011, 305)
COMPOSER = (1735, 1970)
SENT = 'PA3VISIONOK'
PROMPT = 'Transcribe all text in this image. Reply with only that text.'


def nodes_flat(tag):
    out = []
    for nd in pi.nodes(pi.dump(tag)):
        b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        out.append((nd, b))
    return out


def find_and_tap(name, tries=5):
    for i in range(tries):
        for nd, b in nodes_flat('pa3b_find%d' % i):
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 1.6)
                tp.log('  命中 %r @%s' % (b[:50], nd['box']))
                return True
        pi.swipe(1600, 1600, 1600, 800, 280, 1.0)
        time.sleep(0.8)
    return False


def texts():
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump('pa3b'))]


tp.log('=== PA3b %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
pi.tap(*CANCEL_BTN, 1.5)
pi.tap(1000, 1944, 3.0)                      # 重新打开选择器
tp.log('focus=%s' % pi.focused())
# 进「最近」视图（若有）
for nd, b in nodes_flat('pa3b_open'):
    if b.startswith('最近'):
        pi.tap(nd['cx'], nd['cy'], 2.0)
        tp.log('进「最近」%s' % (nd['box'],))
        break
found = find_and_tap('pa3pic')
tp.log('找到 pa3pic = %s' % found)
pi.tap(*OK_BTN, 3.0)
tp.log('focus after ok=%s' % pi.focused())
tp.shot('pa3b_01_attached')
ts = texts()
chips = [x for x in ts if 'pa3pic' in x or 'KB' in x]
for c in chips:
    tp.log('  chip: %s' % c[:90])

pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(40.0)
ts2 = texts()
tp.log('回复含哨兵 = %s' % any(SENT in x for x in ts2))
for x in ts2:
    if SENT in x or 'PA3' in x or 'v1.2.15' in x:
        tp.log('   %s' % x[:120])
tp.shot('pa3b_02_reply')
tp.log('done')
