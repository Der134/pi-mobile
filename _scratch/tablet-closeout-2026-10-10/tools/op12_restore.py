# -*- coding: utf-8 -*-
"""OP12：收尾 —— 关闭目录选择器 → `/cd` 切回 pi agent/default → 复检（主题/工作区/旋转）。"""
import time

import tp
import pi
import w2_walkthrough as W

COMPOSER_PORT = (1163, 3017)
RAIL_CHAT = (95, 616)


def dump_texts(tag):
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


tp.log('=== OP12 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

# 关掉可能还开着的目录选择器
ok, box = W.tap_label('取消', region=(0, 200, 2136, 3190))
tp.log('picker 取消 -> %s %s' % (ok, box))
time.sleep(1.2)

pi.tap(*RAIL_CHAT, 1.8)
pi.tap(*COMPOSER_PORT, 1.3)
pi.sh('input', 'text', '/cd%s/storage/emulated/0/pi%sagent/default' % ('%s', '%s'))
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(4.5)
W.shot('op12_01_cd')
for t in dump_texts('op12_cd'):
    if '工作区' in t or '/storage/' in t or '已进入' in t or '会话' in t:
        tp.log('   %s' % t[:110])

# 复检：设置 → 外观（主题名）
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('外观', region=(100, 200, 1000, 2300), maxarea=900 * 220)
for t in dump_texts('op12_theme'):
    if 'App 主题' in t:
        tp.log('主题: %s' % t[:80])
W.shot('op12_02_theme')

tp.log('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                             pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
tp.log('probe files left = %d' % pi.sh('ls', '/sdcard/Download/').count('closeout'))
tp.log('done')
