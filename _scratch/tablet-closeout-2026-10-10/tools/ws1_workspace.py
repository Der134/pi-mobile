# -*- coding: utf-8 -*-
"""WS1：工作区链路一致性探针 —— 聊天页头 cwd vs 引擎栏「工作区」卡。

对照：在同一会话切换（Download 组 ↔ pi agent/default 组）下分别截图，看两处是否一致。
"""
import re
import time

import tp
import pi
import w2_walkthrough as W

RAIL_CHAT = (95, 616)
RAIL_SESSIONS = (95, 463)


def texts():
    xml = pi.dump('ws1')
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(xml)]


def cwd_from(xs):
    """抓 /storage/… 形态路径（去重保序）。"""
    out = []
    for t in xs:
        for m in re.findall(r'/storage/emulated/[0-9]/[A-Za-z0-9_./ \-]*', t):
            m = m.strip().rstrip('.')
            if m and m not in out:
                out.append(m)
    return out


def pick_session(match):
    pi.tap(*RAIL_SESSIONS, 1.6)
    xml = pi.dump('ws1_sessions')
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if match in d:
            pi.tap(nd['cx'], nd['cy'], 2.5)
            return d[:50]
    return None


tp.log('=== WS1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
pi.rotate('landscape')

for match in ('call the echo tool', 'hi', 'please show a 5-line'):
    got = pick_session(match)
    pi.tap(*RAIL_CHAT, 1.8)
    img, p = tp.shot('ws1_%s' % re.sub(r'[^a-z0-9]+', '_', match)[:20])
    xs = texts()
    paths = cwd_from(xs)
    tp.log('session=%r -> paths: %s' % (got, paths[:6]))
    tp.log('   nonwhite=%s shot=%s' % (pi.nonwhite(img), p))
