# -*- coding: utf-8 -*-
"""PA27：收尾全面复核（零成本）——设备态 + 引擎 + 会话 + 设置项 + 主题。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa27.txt'
PKG = 'com.pipocket.pipoc'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump 失败 %s)' % e)]


L = []
L.append('=== PA27 收尾复核 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
L.append('前台 = %s' % pi.focused())
L.append('截图尺寸 = %s' % (pi.shot_size(),))
L.append('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                               pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
L.append('版本 = %s' % pi.sh('dumpsys', 'package', PKG).split('versionName=')[1].split('\n')[0].strip())

pi.tap(95, 310, 1.8)
L.append('引擎卡 = %s' % [b[:60] for nd, b in dn('pa27_eng') if '运行中' in b or '已停止' in b][:1])
pi.tap(95, 463, 1.6)
cards = [b[:44] for nd, b in dn('pa27_cards') if nd is not None and nd.get('clickable') == 'true' and '·' in b]
L.append('会话 %d 条' % len(cards))
for c in cards[:6]:
    L.append('   ' + c)

pi.tap(95, 772, 1.8)
for nd, b in dn('pa27_nav'):
    if b.startswith('外观') and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.6)
        break
time.sleep(1.0)
rows = [b[:70] for nd, b in dn('pa27_appear') if '主题' in b or '外观' in b]
L.append('外观页 = %s' % rows[:3])
for nd, b in dn('pa27_nav3'):
    if b.startswith('网络') and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.6)
        break
time.sleep(0.9)
L.append('网络页 = %s' % [b[:50] for nd, b in dn('pa27_net') if 'httpProxy' in b][:1])
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
