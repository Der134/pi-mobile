# -*- coding: utf-8 -*-
"""OP8：① B15 诊断开关写入复验（开→关）；② MCP hub（管理入口）；③ 设备还原。

还原项：删除本轮探针会话（2 个 /import 会话 + 1 个误建会话）、工作区切回 pi agent/default、
删除 /sdcard/Download 探针文件、恢复自动旋转。
"""
import re
import time

import tp
import pi
import w2_walkthrough as W

DIAG_SW = (1981, 837)          # 压缩与重试页「compact 诊断帧」开关中心（op7 清单 [2]）
RAIL_SESSIONS = (95, 463)


def switches(xml):
    out = [nd for nd in pi.clickables(xml)
           if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 200
           and nd['box'][3] - nd['box'][1] < 200]
    return sorted(out, key=lambda n: n['box'][1])


def diag_state():
    xml = pi.dump('op8_diag')
    sws = switches(xml)
    for nd in sws:
        if nd['box'][1] > 700 and nd['box'][3] < 1000:
            return nd.get('checked')
    return None


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def delete_session(title_key):
    pi.tap(*RAIL_SESSIONS, 1.6)
    xml = pi.dump('op8_sessions')
    tgt = None
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if title_key in d:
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


tp.log('=== OP8 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

# ① B15 开关写入
W.fresh_app()
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('压缩与重试', region=(100, 200, 1000, 2300), maxarea=900 * 220)
tp.log('诊断开关 初始=%s' % diag_state())
pi.tap(*DIAG_SW, 2.4)
tp.log('诊断开关 拨后=%s' % diag_state())
W.shot('op8_01_diag_on')
pi.tap(*DIAG_SW, 2.4)
tp.log('诊断开关 还原=%s' % diag_state())
W.shot('op8_02_diag_off')

# ② MCP hub
W.tap_label('MCP 协议生态', region=(100, 200, 1000, 2300), maxarea=900 * 220)
xml = pi.dump('op8_mcp')
card = None
for nd in pi.clickables(xml):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
    if 'MCP 服务器' in b or '暴露模式' in b:
        card = nd
        break
tp.log('MCP 组卡 = %s' % (card['box'] if card else None))
if card:
    pi.tap(card['cx'], card['cy'], 2.5)
    W.shot('op8_10_mcp_hub')
    for nd in pi.nodes(pi.dump('op8_hub')):
        b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if len(b) > 4:
            tp.log('   hub: %s' % b[:100])

# ③ 还原：删探针会话
for key in ('call the echo tool', 'read /sdcard/Download/f5pic', '%2Ftree'):
    tp.log('删除会话 %r -> %s' % (key, delete_session(key)))

# ④ 工作区切回 pi agent/default（/cd 本地命令）
pi.tap(95, 616, 1.6)                       # rail 聊天
pi.tap(1735, 1970, 1.2)                    # composer
pi.sh('input', 'text', '/cd%s/storage/emulated/0/pi%sagent/default' % ('%s', '%s'))
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
time.sleep(3.5)
W.shot('op8_20_cd_back')

# ⑤ 删 /sdcard 探针文件
pi.sh('rm', '-f', '/sdcard/Download/closeout_mcp.jsonl', '/sdcard/Download/closeout_img.jsonl')
tp.log('残留检查: %s' % pi.sh('ls', '/sdcard/Download/ | grep -c closeout').strip())
pi.restore_rotation()
tp.log('rotation restored; accel=%s user=%s' % (
    pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
    pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
tp.log('done')
