# -*- coding: utf-8 -*-
"""WS2：判定「引擎栏工作区卡」是否为**启动时读一次**的陈旧值。

对照：不重启（现状） vs 重启 App 后 —— 同一屏里取
  ① 聊天页头 cwd（`_svc.cwdOverride`） ② 引擎栏工作区卡（`_ws.currentPath()`）。
再切到另一个工作区的会话（Download 组 ↔ pi agent/default 组）复看两处。
"""
import re
import time

import tp
import pi
import w2_walkthrough as W

RAIL_CHAT = (95, 616)
RAIL_SESSIONS = (95, 463)
RAIL_ENGINE = (95, 310)


def paths():
    xml = pi.dump('ws2')
    head = []
    card = []
    for nd in pi.nodes(xml):
        blob = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
        for m in re.findall(r'/storage/emulated/[0-9]/[A-Za-z0-9_./\- ]*', blob):
            m = m.strip().rstrip('.')
            if not m:
                continue
            x1, y1, x2, y2 = nd['box']
            cx = (x1 + x2) // 2
            if cx < 2400 and y1 < 400:
                head.append(m)
            elif cx > 2400:
                card.append(m)
    return head[:2], card[:2]


def pick(match):
    pi.tap(*RAIL_SESSIONS, 1.6)
    xml = pi.dump('ws2_sessions')
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if match in d:
            pi.tap(nd['cx'], nd['cy'], 2.5)
            return True
    return False


def report(tag):
    pi.tap(*RAIL_CHAT, 1.6)
    h, c = paths()
    img, p = tp.shot('ws2_%s' % tag)
    tp.log('%-28s header=%s engine-card=%s nonwhite=%s' % (tag, h, c, pi.nonwhite(img)))


tp.log('=== WS2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
pi.rotate('landscape')

tp.log('-- 不重启（现状） --')
if pick('call the echo tool'):
    report('A_download_now')
if pick('hi '):
    report('B_piagent_now')

tp.log('-- 重启 App 后 --')
W.fresh_app()
if pick('call the echo tool'):
    report('C_download_restart')
if pick('hi '):
    report('D_piagent_restart')
