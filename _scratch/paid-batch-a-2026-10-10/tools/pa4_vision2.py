# -*- coding: utf-8 -*-
"""PA4：视觉附件（完成版）—— 先把模型切成支持图像的 `deepseek-flash`，再附着 pa3pic.png 发送。

判据：附件芯片 + 单条气泡（ISSUE-088 不回归）+ 回复含图内唯一哨兵 `PA3VISIONOK`。
"""
import time

import tp
import pi

OK_BTN = (2152, 1838)
COMPOSER = (1735, 1970)
CANCEL_BTN = (1011, 305)
SENT = 'PA3VISIONOK'
PROMPT = 'Transcribe all text in this image. Reply with only that text.'


def flat(tag):
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def pick_model(name):
    xml = pi.dump('pa4_chip')
    chip = None
    for nd in pi.clickables(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '·' in b and nd['box'][1] < 330 and 900 < nd['box'][0] < 1500:
            chip = nd
            break
    if chip is None:
        return 'no-chip', None
    before = ((chip.get('content-desc') or '')).replace('&#10;', ' ').strip()[:40]
    pi.tap(chip['cx'], chip['cy'], 2.0)
    for i in range(6):
        x2 = pi.dump('pa4_pick%d' % i)
        for nd in pi.clickables(x2):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return 'picked:%s' % b.strip()[:40], before
        pi.swipe(1600, 1600, 1600, 700, 260, 0.8)
    return 'not-found', before


def attach(name, tries=6):
    pi.tap(1000, 1944, 3.0)                 # + 附件
    tp.log('  picker focus=%s' % pi.focused())
    for i in range(tries):
        for nd in pi.nodes(pi.dump('pa4_find%d' % i)):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 1.6)
                pi.tap(*OK_BTN, 3.0)
                return True
        pi.swipe(1600, 1600, 1600, 800, 280, 1.0)
        time.sleep(0.8)
    pi.tap(*CANCEL_BTN, 1.5)
    return False


tp.log('=== PA4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
tp.log('当前提示词条: %s' % [x for x in flat('pa4_pre') if '附件' in x][:2])
r, before = pick_model('deepseek-flash')
tp.log('切模型: before=%r -> %s' % (before, r))
tp.shot('pa4_00_model')

ok = attach('pa3pic')
tp.log('附着 pa3pic = %s' % ok)
chips = [x for x in flat('pa4_chip2') if 'pa3pic' in x or 'KB' in x]
tp.log('附件芯片: %s' % chips[:3])

pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(40.0)
ts = flat('pa4_reply')
tp.log('回复含哨兵 %s = %s' % (SENT, any(SENT in x for x in ts)))
for x in ts:
    if SENT in x or 'v1.2.15' in x or 'cannot' in x or "can't" in x:
        tp.log('   %s' % x[:120])
tp.shot('pa4_01_reply')
tp.log('done')
