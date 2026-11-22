# -*- coding: utf-8 -*-
"""PD8：聊天页顶栏显示会话名（v1.2.19）+ 探针会话清理。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
LAND = (3200, 2136)
NAME = 'PD-RENAMED3'


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


tp.log('=== PD8 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# ① 打开有名字的会话 → 顶栏应显示名字
pi.tap(*RAIL_SESSIONS, 1.8)
target = None
for nd, b in dn('pd8_cards'):
    if nd.get('clickable') == 'true' and b.startswith(NAME):
        target = nd
        break
tp.log('找到命名会话卡 = %s' % (target is not None))
if target is not None:
    pi.tap(target['cx'], target['cy'], 3.0)
    pi.tap(*RAIL_CHAT, 2.0)
    head = [b for nd, b in dn('pd8_chat') if NAME in b]
    tp.log('① 聊天页顶栏含 %s = %s' % (NAME, [h[:60] for h in head[:2]]))
    W.shot('pd8_01_header')

# ② 清理探针会话（按标题前缀）
probes = ['reply with exactly EXPORTOK', 'reply with exactly PA1OK', 'PD-', 'Use the codemode tool',
          'Write a very long 2000', 'reply with exactly B429PROBE', 'reply', '（无文本消息）']
removed = {}
for key in probes:
    n = 0
    for _ in range(4):
        pi.tap(*RAIL_SESSIONS, 1.8)
        card = None
        for nd, b in dn('pd8_%s' % key[:6]):
            if nd.get('clickable') == 'true' and b.startswith(key) and '·' in b:
                card = nd
                break
        if card is None:
            break
        long_press(card['cx'], card['cy'])
        ok = False
        for nd, b in dn('pd8_m'):
            if b == '删除会话':
                pi.tap(nd['cx'], nd['cy'], 1.4)
                ok = True
                break
        if not ok:
            break
        ok2 = False
        for nd, b in dn('pd8_c'):
            if b == '删除':
                pi.tap(nd['cx'], nd['cy'], 1.8)
                ok2 = True
                break
        if not ok2:
            break
        n += 1
    removed[key] = n
tp.log('② 删除计数 = %s' % removed)
pi.tap(*RAIL_SESSIONS, 1.8)
left = [b[:40] for nd, b in dn('pd8_left') if nd.get('clickable') == 'true' and '·' in b]
tp.log('② 剩余会话数 = %d；前 4: %s' % (len(left), left[:4]))
W.shot('pd8_02_cleaned')
tp.log('done')
