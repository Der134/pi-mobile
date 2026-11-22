# -*- coding: utf-8 -*-
"""OP14：清理 OP13 探针（删会话 + 删 fixture + 工作区切回 pi agent/default）+ 复检。"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER_PORT = (1163, 3017)


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def delete_one(key):
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('op14_s')
    tgt = None
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if key in d:
            tgt = nd
            break
    if tgt is None:
        return 'not-found'
    long_press(tgt['cx'], tgt['cy'])
    ok, _ = W.tap_label('删除会话', region=(200, 200, 2136, 3190))
    if not ok:
        return 'no-menu'
    time.sleep(1.3)
    ok2, _ = W.tap_label('删除', region=(200, 200, 2136, 3190))
    time.sleep(1.7)
    return 'deleted' if ok2 else 'no-confirm'


tp.log('=== OP14 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
tp.log('删除 图片探针会话 -> %s' % delete_one('read /sdcard/Download/f5pic'))

# 工作区切回
pi.tap(*RAIL_CHAT, 1.6)
pi.tap(*COMPOSER_PORT, 1.3)
pi.sh('input', 'text', '/cd%s/storage/emulated/0/pi%sagent/default' % ('%s', '%s'))
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(4.0)
W.shot('op14_01_cd')
xs = [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
      for nd in pi.nodes(pi.dump('op14_cd'))]
for t in xs:
    if '工作区' in t and '/storage/' in t:
        tp.log('   cd: %s' % t.strip()[:100])

pi.sh('rm', '-f', '/sdcard/Download/img2.jsonl')
tp.log('closeout/img 残留计数 = %d' % (pi.sh('ls', '/sdcard/Download/').count('img2') +
                                      pi.sh('ls', '/sdcard/Download/').count('closeout')))
tp.log('done')
