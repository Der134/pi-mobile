# -*- coding: utf-8 -*-
"""PS2：steer / followUp 真机抽样（流式中发第二条 → 询问弹层 → 两种选择各验一次）。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\ps2.txt'
RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)
LONG = 'Write a very long 2000-word essay about the history of the Roman Empire. Output only the essay.'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def send(text, wait=0.0):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')
    if wait:
        time.sleep(wait)


L = []
L.append('=== PS2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# 新会话（隔离）
pi.tap(*RAIL_SESSIONS, 1.6)
for nd, b in dn('ps2_new'):
    if '新建' in b and nd is not None and (nd['box'][2] - nd['box'][0]) < 700:
        pi.tap(nd['cx'], nd['cy'], 2.5)
        break
pi.tap(*RAIL_CHAT, 1.8)

# ① 长输出（进入流式）
send(LONG)
time.sleep(3.0)
L.append('流式中输入区控件: %s' % [list(nd['box']) for nd, b in dn('ps2_stream') if nd is not None and nd['box'][1] > 1850][:4])
W.shot('ps2_01_streaming')

# ② 流式中发第二条 → 期望「steer / followUp」询问
send('reply with exactly STEEROK')
time.sleep(2.5)
ask = [b[:110] for nd, b in dn('ps2_ask') if b]
L.append('询问弹层文本: %s' % ask[:12])
W.shot('ps2_02_ask')

# ③ 选 steer
chosen = None
for nd, b in dn('ps2_opts'):
    if ('steer' in b.lower() or '引导' in b or '插入' in b) and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        chosen = b
        break
L.append('选择 = %r' % (chosen,))
time.sleep(20.0)
after = [b[:120] for nd, b in dn('ps2_after') if b]
L.append('选择后页面文本（含 STEEROK / 引导 的项）:')
for a in after:
    if 'STEEROK' in a or 'steer' in a.lower() or '引导' in a or '队列' in a:
        L.append('   ' + a)
W.shot('ps2_03_after_steer')
L.append('统计条: %s' % [b[:90] for nd, b in dn('ps2_stats') if 'tok' in b][:2])

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
