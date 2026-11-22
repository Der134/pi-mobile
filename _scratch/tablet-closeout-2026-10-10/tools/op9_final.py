# -*- coding: utf-8 -*-
"""OP9：MCP hub 入口 + 设备还原（删探针会话 / 工作区回 pi agent/default / 删 /sdcard 探针 / 恢复自动旋转）。"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def delete_session(key):
    pi.tap(*RAIL_SESSIONS, 1.6)
    xml = pi.dump('op9_sessions')
    tgt = None
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if key in d:
            tgt = nd
            break
    if tgt is None:
        return 'not-found'
    long_press(tgt['cx'], tgt['cy'])
    ok, box = W.tap_label('删除会话', region=(600, 200, 3200, 2200))
    if not ok:
        return 'no-menu'
    time.sleep(1.2)
    ok2, box2 = W.tap_label('删除', region=(600, 200, 3200, 2200), maxarea=900 * 200)
    time.sleep(1.6)
    return 'deleted' if ok2 else 'no-confirm'


tp.log('=== OP9 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

# ① MCP hub
W.fresh_app()
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('MCP 协议生态', region=(100, 200, 1000, 2300), maxarea=900 * 220)
xml = pi.dump('op9_mcp')
card = None
for nd in pi.clickables(xml):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
    if 'MCP 服务器' in b or '暴露模式' in b:
        card = nd
        break
tp.log('MCP 组卡 = %r' % (card['box'] if card else None,))
if card:
    pi.tap(card['cx'], card['cy'], 2.5)
    W.shot('op9_10_mcp_hub')
    for nd in pi.nodes(pi.dump('op9_hub')):
        b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if len(b) > 4:
            tp.log('   hub: %s' % b[:100])

# ② 删探针会话
for key in ('call the echo tool', 'read /sdcard/Download/f5pic', '%2Ftree'):
    tp.log('删除会话 %r -> %s' % (key, delete_session(key)))

# ③ 工作区切回 pi agent/default
pi.tap(95, 616, 1.6)
pi.tap(1735, 1970, 1.2)
pi.sh('input', 'text', '/cd%s/storage/emulated/0/pi%sagent/default' % ('%s', '%s'))
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
time.sleep(4.0)
W.shot('op9_20_cd_back')

# ④ 删 /sdcard 探针 + 恢复自动旋转
pi.sh('rm', '-f', '/sdcard/Download/closeout_mcp.jsonl', '/sdcard/Download/closeout_img.jsonl')
tp.log('残留检查（closeout 计数）= %r' % pi.sh('ls', '/sdcard/Download/').count('closeout'))
pi.restore_rotation()
tp.log('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                             pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
tp.log('done')
