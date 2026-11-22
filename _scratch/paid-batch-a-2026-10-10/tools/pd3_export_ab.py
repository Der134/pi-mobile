# -*- coding: utf-8 -*-
"""PD3（缺陷 A/B，零成本）：冷启动后引擎栏「导出 HTML」失败 vs 切会话后成功 vs 聊天菜单入口。

判据：toast 原文（dump XML 读 UTF-8，避免控制台乱码）。
"""
import io
import re
import sys
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def toast(tag):
    """点完立刻 dump，读 XML 里的中文原文（控制台会乱码）。"""
    txt = pi.dump(tag)
    for m in re.finditer(r'(?:text|content-desc)="([^"]*(?:导出|Bad state)[^"]*)"', txt):
        line = m.group(1).replace('&#10;', ' / ')
        if line.strip() != '导出 HTML':
            return line
    return None


def flat(tag):
    try:
        return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


tp.log('=== PD3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# A. 冷启动 + 直接导出（引擎栏）
pi.tap(95, 616, 1.6)
W.tap_label('导出 HTML', region=(1900, 200, 3200, 2136))
a = toast('pd3_A')
tp.log('A 冷启动直点导出: %r' % a)
time.sleep(0.6)

# 会话页「当前会话」高亮（读 currentSessionFile 的另一处）
pi.tap(95, 463, 1.8)
cur = [x[:50] for x in flat('pd3_sessions') if '当前' in x or '已选中' in x]
tp.log('A 会话页高亮文本: %s' % cur[:3])

# B. 切到另一个会话后再导出
switched = None
for nd in pi.clickables(pi.dump('pd3_sw')):
    d = (nd.get('content-desc') or '').replace('&#10;', ' ')
    if d.startswith('Use the codemode') or d.startswith('Write a very long'):
        pi.tap(nd['cx'], nd['cy'], 2.6)
        switched = d[:40]
        break
tp.log('B 已切到: %r' % switched)
pi.tap(95, 616, 1.6)
W.tap_label('导出 HTML', region=(1900, 200, 3200, 2136))
b = toast('pd3_B')
tp.log('B 切会话后导出: %r' % b)
time.sleep(0.6)

# C. 冷启动 + 聊天页菜单（⋮ → 导出 HTML）
W.fresh_app()
require_app()
pi.tap(95, 616, 1.6)
xml = pi.dump('pd3_more')
more = None
for nd in pi.clickables(xml):
    d = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
    if '更多' in d and nd['box'][1] < 330:
        more = nd
        break
tp.log('C 更多菜单: %s' % (None if more is None else list(more['box']),))
if more:
    pi.tap(more['cx'], more['cy'], 1.8)
    ok, box = W.tap_label('导出 HTML', region=(600, 200, 3200, 2136))
    tp.log('C 菜单项 -> %s %s' % (ok, box))
    c = toast('pd3_C')
    tp.log('C 聊天菜单导出: %r' % c)
tp.log('done')
