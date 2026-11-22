# -*- coding: utf-8 -*-
"""PB6（B4 验证）：真实中止 → 错误卡正文应为可执行说明（不再兜底「请求失败。」）。"""
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
COMPOSER = (1735, 1970)
STOP = (2300, 1940)
LONG = ('Write a very long 2000-word essay about the history of the Roman Empire. '
        'Output only the essay.')


def flat(tag):
    try:
        return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('  (dump %s 失败：%s)' % (tag, e))
        return []


def pick_model(name):
    for nd in pi.clickables(pi.dump('pb6_chip')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '·' in b and nd['box'][1] < 330 and 900 < nd['box'][0] < 1500:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            break
    for i in range(10):
        for nd in pi.clickables(pi.dump('pb6_pick%d' % i)):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return 'picked:%s' % b.strip()[:40]
        pi.swipe(1600, 1700, 1600, 700, 260, 0.8)
    return 'not-found'


tp.log('=== PB6 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != LAND:
    pi.rotate('landscape')
pi.tap(95, 310, 1.8)
ok, _ = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
if ok:
    tp.log('引擎已启动')
    time.sleep(10.0)
pi.tap(95, 616, 1.6)
tp.log('模型 -> %s' % pick_model('deepseek-flash'))

pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', LONG.replace(' ', '%s'))
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
time.sleep(1.8)
W.shot('pb6_01_streaming')
pi.tap(*STOP, 1.0)
tp.log('已点停止键（流式中）')
time.sleep(6.0)
W.shot('pb6_02_aborted')
ts = flat('pb6_after')
tp.log('中止后错误卡相关文本：')
for x in ts:
    if any(k in x for k in ('中止', '不完整', '原始错误', '请求失败')):
        tp.log('   %s' % x[:150])
body_ok = any('已按你的要求中止' in x for x in ts)
fallback = any('请求失败。' in x for x in ts)
tp.log('判定：含可执行正文=%s 含兜底「请求失败。」=%s' % (body_ok, fallback))
tp.log('done')
