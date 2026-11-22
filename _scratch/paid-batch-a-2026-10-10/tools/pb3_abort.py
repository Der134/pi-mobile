# -*- coding: utf-8 -*-
"""PB3（批次 B）：真实**中止**（长输出中途停止）的 App 侧表现与归因。"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)
LAND = (3200, 2136)


def flat(tag):
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def pick_model(name):
    xml = pi.dump('pb3_chip')
    chip = None
    for nd in pi.clickables(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '·' in b and nd['box'][1] < 330 and 900 < nd['box'][0] < 1500:
            chip = nd
            break
    if chip is None:
        return 'no-chip'
    pi.tap(chip['cx'], chip['cy'], 2.0)
    for i in range(10):
        for nd in pi.clickables(pi.dump('pb3_pick%d' % i)):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return 'picked:%s' % b.strip()[:45]
        pi.swipe(1600, 1700, 1600, 700, 260, 0.8)
    return 'not-found'


def composer_controls():
    out = []
    for nd in pi.clickables(pi.dump('pb3_ctl')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if nd['box'][1] > 1850:
            out.append((nd['box'], b[:40]))
    return out


tp.log('=== PB3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != LAND:
    pi.rotate('landscape')
pi.tap(*RAIL_CHAT, 1.6)
tp.log('切模型 -> %s' % pick_model('deepseek-flash'))

# 发送长输出请求（用于中途停止）
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text',
      'Write a very long 2000-word essay about the history of the Roman Empire. Output only the essay.')
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(10.0)
tp.log('发送后输入区控件: %s' % composer_controls())
W.shot('pb3_01_streaming')

# 找停止键并点
stop = None
for nd in pi.clickables(pi.dump('pb3_stop')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
    if any(k in b for k in ('停止', '中止', 'Stop', 'stop')) or (nd['box'][1] > 1850 and nd['box'][0] > 2600):
        stop = nd
        break
tp.log('停止键 = %r' % ((stop['box'], ((stop.get('content-desc') or '') + (stop.get('text') or ''))[:30]) if stop else None,))
if stop is not None:
    pi.tap(stop['cx'], stop['cy'], 2.5)
    tp.log('已点停止')
else:
    tp.log('!! 未找到停止键（记录为缺口）')
time.sleep(8.0)
ts = flat('pb3_after')
tp.log('中止后文本：')
for x in ts:
    if any(k in x for k in ('中止', '停止', '取消', '失败', 'abort', 'Abort', 'cancelled')):
        tp.log('   %s' % x[:130])
W.shot('pb3_02_aborted')
tp.log('done')
