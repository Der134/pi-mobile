# -*- coding: utf-8 -*-
"""PA12（v1.2.21 验证）：A9 组头连续化 + 过滤空态与一键出口。零成本（只 /import 夹具）。"""
import io
import subprocess
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa12.txt'
RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '02888C1205441540'
BASE = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10'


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
    nd, b = toggle_label(tag)
    if nd is None:
        return None
    pi.tap(min(nd['box'][2] + 34, 3150), (nd['box'][1] + nd['box'][3]) // 2, 2.5)
    return b


def snap(tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    nd, b = toggle_label(tag + '_t')
    cards = [b2[:48] for nd2, b2 in dn(tag + '_c')
             if nd2 is not None and nd2.get('clickable') == 'true' and '·' in b2]
    groups = [b2[:52] for nd2, b2 in dn(tag + '_g') if b2.startswith('工作区 · ')]
    empty = [b2[:90] for nd2, b2 in dn(tag + '_e') if '没有' in b2 or '暂无' in b2 or '还没有' in b2]
    action = [b2[:30] for nd2, b2 in dn(tag + '_a') if '显示全部工作区' in b2]
    return (b or '?'), cards, groups, empty, action


def send(text, wait=0.0):
    pi.tap(*RAIL_CHAT, 1.4)
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')
    if wait:
        time.sleep(wait)


def search(text):
    pi.tap(*RAIL_SESSIONS, 1.8)
    for nd, b in dn('pa12_search'):
        if nd is not None and '搜索会话' in b and nd['box'][1] < 320:
            pi.tap(nd['cx'], nd['cy'], 0.9)
            break
    pi.sh('input', 'text', text)
    time.sleep(1.6)


L = []
L.append('=== PA12 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if 'pipocket' not in pi.focused():
    sys.exit(1)
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# 造交错 mtime：先 import Download 夹具，再 import default 夹具
for f in ('dlonly.jsonl', 'defonly.jsonl'):
    subprocess.run([ADB, '-s', SERIAL, 'push', BASE + '\\' + f, '/sdcard/Download/' + f],
                   capture_output=True, timeout=120)
    send('/import /sdcard/Download/%s' % f, wait=6.5)
    L.append('import %s 回执 = %s' % (f, [b[:70] for nd, b in dn('pa12_i') if '导入' in b][:1]))

t0, c0, g0, e0, a0 = snap('pa12_off')
L.append('① 关（默认）：%s；卡片 %d；组头 %d 个 = %s' % (t0, len(c0), len(g0), g0))
for c in c0:
    L.append('   ' + c)
W.shot('pa12_01_grouped')

L.append('② 打开过滤：%s' % (switch_tap('pa12_sw'),))
t1, c1, g1, e1, a1 = snap('pa12_on')
L.append('   开关文本 = %s；卡片 %d；组头 %d 个 = %s' % (t1, len(c1), len(g1), g1))
W.shot('pa12_02_filtered')

# 搜索只在**另一个工作区**存在的标题 ⇒ 过滤 + 搜索 = 空 ⇒ 看新空态
search('DLONLY')
t2, c2, g2, e2, a2 = snap('pa12_empty')
L.append('③ 过滤中搜 DLONLY：卡片 %d；空态 = %s；动作 = %s' % (len(c2), e2[:1], a2[:1]))
W.shot('pa12_03_empty')

# 点「显示全部工作区」⇒ 过滤关，搜索仍在 ⇒ 应看到 DL 那条
act = None
for nd, b in dn('pa12_act'):
    if '显示全部工作区' in b and nd is not None:
        act = nd
        break
L.append('「显示全部工作区」节点 = %r' % ((None if act is None else list(act['box'])),))
if act is not None:
    pi.tap(act['cx'], act['cy'], 2.5)
t3, c3, g3, e3, a3 = snap('pa12_after')
L.append('④ 点后：%s；卡片 %d；标题含 DLONLY 的卡 = %d' % (
    t3, len(c3), sum(1 for c in c3 if 'DLONLY' in c)))
W.shot('pa12_04_after_action')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
