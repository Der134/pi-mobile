# -*- coding: utf-8 -*-
"""OP10：收尾还原 —— 工作区切回 pi agent/default + 删除 3 个探针会话 + 复检。"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def delete_session(key):
    pi.tap(*RAIL_SESSIONS, 1.6)
    xml = pi.dump('op10_sessions')
    tgt = None
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if key in d:
            tgt = nd
            break
    if tgt is None:
        return 'not-found'
    long_press(tgt['cx'], tgt['cy'])
    ok, _ = W.tap_label('删除会话', region=(600, 200, 3200, 2200))
    if not ok:
        return 'no-menu'
    time.sleep(1.2)
    ok2, _ = W.tap_label('删除', region=(600, 200, 3200, 2200), maxarea=900 * 200)
    time.sleep(1.6)
    return 'deleted' if ok2 else 'no-confirm'


tp.log('=== OP10 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()

# ① 工作区切回 pi agent/default
pi.tap(*RAIL_CHAT, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', '/cd%s/storage/emulated/0/pi%sagent/default' % ('%s', '%s'))
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
time.sleep(4.0)
W.shot('op10_01_cd_back')
for nd in pi.nodes(pi.dump('op10_cd')):
    b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    if '已进入' in b or '工作区' in b or '/storage/' in b:
        tp.log('   cd: %s' % b[:110])

# ② 删探针会话
for key in ('call the echo tool', 'read /sdcard/Download/f5pic', '%2Ftree'):
    tp.log('删除会话 %r -> %s' % (key, delete_session(key)))
W.shot('op10_02_sessions_after')

# ③ 复检
xs = []
for nd in pi.nodes(pi.dump('op10_final')):
    b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    if b:
        xs.append(b)
tp.log('残留探针标题命中 = %s' % [k for k in ('call the echo tool', 'read /sdcard/Download/f5pic', '%2Ftree')
                                 if any(k in x for x in xs)])
tp.log('done')
