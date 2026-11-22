# -*- coding: utf-8 -*-
"""PC2：清理 B16 失败探针会话 + 复核设备状态（代理/诊断/E 引擎/旋转）。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pc2.txt'
RAIL_SESSIONS = (95, 463)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def cards(tag):
    pi.tap(*RAIL_SESSIONS, 1.6)
    return [(nd, b) for nd, b in dn(tag)
            if nd is not None and nd.get('clickable') == 'true' and '·' in b]


L = []
L.append('=== PC2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

removed = 0
for _ in range(8):
    tgt = None
    for nd, b in cards('pc2_c'):
        if 'B16PROBE' in b or 'B16PROBE'.lower() in b.lower():
            tgt = nd
            break
    if tgt is None:
        break
    pi.sh('input', 'swipe', tgt['cx'], tgt['cy'], tgt['cx'], tgt['cy'], 900)
    time.sleep(1.6)
    ok = False
    for nd, b in dn('pc2_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            ok = True
            break
    if not ok:
        break
    for nd, b in dn('pc2_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('删除 B16 探针 = %d' % removed)

cs = cards('pc2_after')
L.append('剩余会话 %d 条' % len(cs))
for nd, b in cs[:8]:
    L.append('   ' + b[:70])

# 设置复核
pi.tap(95, 772, 1.8)
W.tap_label('网络', region=(100, 200, 1400, 2300), maxarea=900 * 220)
time.sleep(1.0)
L.append('网络页 = %s' % [b[:50] for nd, b in dn('pc2_net') if 'httpProxy' in b or '定时' in b][:2])
W.tap_label('压缩与重试', region=(100, 200, 1400, 2300), maxarea=900 * 220)
time.sleep(1.0)
sws = sorted([nd for nd in pi.clickables(pi.dump('pc2_sw'))
              if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
              and nd['box'][3] - nd['box'][1] < 220], key=lambda n: n['box'][1])
L.append('开关（自动压缩/自动重试/诊断帧）= %s' % [nd.get('checked') for nd in sws[:3]])

pi.tap(95, 310, 1.8)
L.append('引擎状态 = %s' % [b[:40] for nd, b in dn('pc2_eng') if '运行' in b or '已停止' in b][:2])
L.append('前台 = %s' % pi.focused())
L.append('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                               pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
