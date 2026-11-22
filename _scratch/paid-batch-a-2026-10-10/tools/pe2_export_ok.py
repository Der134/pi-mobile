# -*- coding: utf-8 -*-
"""PE2（ISSUE-094 完整闭环）：冷启动 → 发一条消息（极小付费）→ 引擎栏导出 ⇒ 应收到 `已导出 …html`。"""
import re
import sys
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
COMPOSER = (1735, 1970)


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def toast(tag, pat):
    txt = pi.dump(tag)
    for m in re.finditer(r'(?:text|content-desc)="([^"]*)"', txt):
        line = m.group(1).replace('&#10;', ' / ')
        if re.search(pat, line) and line.strip() != '导出 HTML':
            return line
    return None


tp.log('=== PE2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# 冷启动 → 发一条消息（建立可导出内容）
pi.tap(95, 616, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', 'reply%s%s' % ('%swith', '%sexactly%sEXPORTOK'))
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(12.0)
W.shot('pe2_00_sent')
tp.log('回复含 EXPORTOK = %s' % any('EXPORTOK' in ((nd.get('content-desc') or '') + (nd.get('text') or ''))
                                    for nd in pi.nodes(pi.dump('pe2_reply'))))

# 不切会话，直接导出（正是修复前失败的路径）
W.tap_label('导出 HTML', region=(1900, 200, 3200, 2136))
line = toast('pe2_export', r'导出|Bad state|export_html')
tp.log('冷启动 + 有消息 → 导出回执: %r' % line)
time.sleep(0.8)
W.shot('pe2_01_exported')

# 会话卡（新会话标题）
pi.tap(95, 463, 1.8)
cards = [((nd.get('content-desc') or '')).replace('&#10;', ' ')[:60] for nd in pi.nodes(pi.dump('pe2_cards'))
         if 'EXPORTOK' in ((nd.get('content-desc') or ''))]
tp.log('会话卡：%s' % cards[:2])
tp.log('done')
