# -*- coding: utf-8 -*-
"""PA10（A9 验证完整版）：在 Download 建零成本探针会话 → 开关 ON/OFF 对比 → 重启验持久化 → 清理复原。"""
import io
import os
import subprocess
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa10.txt'
RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '02888C1205441540'
FIX_LOCAL = r'F:\workspace\pi-mobile\_scratch\a3-stall-2026-10-10\a3small.jsonl'
FIX_REMOTE = '/sdcard/Download/a3small.jsonl'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def toggle_label(tag):
    for nd, b in dn(tag):
        if nd is not None and (b.startswith('全部工作区') or b.startswith('当前工作区')):
            return nd, b
    return None, None


def switch_tap(tag):
    """开关在标签右侧约 30px 处；返回是否点到。"""
    nd, b = toggle_label(tag)
    if nd is None:
        return None
    x = min(nd['box'][2] + 34, 3150)
    y = (nd['box'][1] + nd['box'][3]) // 2
    pi.tap(x, y, 2.5)
    return (nd['box'], b)


def snapshot(tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    nd, b = toggle_label(tag + '_t')
    cards = [b2[:52] for nd2, b2 in dn(tag + '_c')
             if nd2 is not None and nd2.get('clickable') == 'true' and '·' in b2]
    groups = [b2[:64] for nd2, b2 in dn(tag + '_g') if b2.startswith('工作区 · ')]
    return (b if b else '?'), cards, groups


def send(text, wait=0.0):
    pi.tap(*RAIL_CHAT, 1.4)
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')
    if wait:
        time.sleep(wait)


L = []
L.append('=== PA10 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if 'pipocket' not in pi.focused():
    sys.exit(1)
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# ① 零成本在 Download 建探针会话
subprocess.run([ADB, '-s', SERIAL, 'push', FIX_LOCAL, FIX_REMOTE], capture_output=True, timeout=120)
send('/cd /storage/emulated/0/Download', wait=3.0)
L.append('切工作区回执 = %s' % [b[:80] for nd, b in dn('pa10_cd') if '工作区' in b][:1])
send('/import %s' % FIX_REMOTE, wait=6.0)
L.append('导入回执 = %s' % [b[:70] for nd, b in dn('pa10_imp') if '导入' in b][:1])

# ② 默认 OFF：全部会话
t0, c0, g0 = snapshot('pa10_off')
L.append('① 默认（关）：%s；会话 %d 条；组头 %d 个 = %s' % (t0, len(c0), len(g0), g0))
W.shot('pa10_01_off')

# ③ 打开
r = switch_tap('pa10_sw')
L.append('点开关 = %r' % (r,))
t1, c1, g1 = snapshot('pa10_on')
L.append('② 打开：%s；会话 %d 条；组头 %d 个 = %s' % (t1, len(c1), len(g1), g1))
for c in c1:
    L.append('   ' + c)
W.shot('pa10_02_on')

# ④ 关回
r2 = switch_tap('pa10_sw2')
t2, c2, g2 = snapshot('pa10_off2')
L.append('③ 关回：%s；会话 %d 条；组头 %d 个（点开关=%r）' % (t2, len(c2), len(g2), r2))

# ⑤ 持久化：开 → 重启 → 读
switch_tap('pa10_sw3')
W.fresh_app()
time.sleep(2.5)
t3, c3, g3 = snapshot('pa10_persist')
L.append('④ 开启后重启：%s；会话 %d 条（持久化 = %s）' % (t3, len(c3), t3.startswith('当前工作区')))
W.shot('pa10_03_persist')

# ⑥ 复原为关 + 清理探针 + 切回 default
switch_tap('pa10_sw4')
t4, c4, _ = snapshot('pa10_final')
L.append('⑤ 复原：%s；会话 %d 条' % (t4, len(c4)))

# 删除 Download 探针会话
removed = 0
for _ in range(4):
    pi.tap(*RAIL_SESSIONS, 1.8)
    tgt = None
    for nd, b in dn('pa10_del'):
        if nd is not None and nd.get('clickable') == 'true' and ('A3SMALL' in b or 'a3small' in b):
            tgt = nd
            break
    if tgt is None:
        break
    pi.sh('input', 'swipe', tgt['cx'], tgt['cy'], tgt['cx'], tgt['cy'], 900)
    time.sleep(1.6)
    ok = False
    for nd, b in dn('pa10_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            ok = True
            break
    if not ok:
        break
    for nd, b in dn('pa10_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('删除探针会话 = %d' % removed)
send('/cd /storage/emulated/0/pi agent/default', wait=3.0)
L.append('切回 default 回执 = %s' % [b[:80] for nd, b in dn('pa10_cd2') if '工作区' in b][:1])
subprocess.run([ADB, '-s', SERIAL, 'shell', 'rm', '-f', FIX_REMOTE], capture_output=True, timeout=60)
t5, c5, g5 = snapshot('pa10_last')
L.append('最终：%s；会话 %d 条；组头 = %s' % (t5, len(c5), g5))
for c in c5:
    L.append('   ' + c)
W.shot('pa10_04_final')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
