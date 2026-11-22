# -*- coding: utf-8 -*-
"""PS3：steer 与 followUp 各跑一遍（选选项 **后必须点「确认发送」**）。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\ps3.txt'
RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)
LONG = 'Write a very long 2000-word essay about the history of the Roman Empire. Output only the essay.'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def send(text):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')


def new_session():
    pi.tap(*RAIL_SESSIONS, 1.6)
    for nd, b in dn('ps3_new'):
        if '新建' in b and nd is not None and (nd['box'][2] - nd['box'][0]) < 700:
            pi.tap(nd['cx'], nd['cy'], 2.5)
            break
    pi.tap(*RAIL_CHAT, 1.8)


def choose_and_confirm(marker):
    """点含 marker 的选项 → 再点「确认发送」。返回 (选项文本, 是否确认)。"""
    opt = None
    for nd, b in dn('ps3_opt'):
        if marker in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.5)
            opt = b[:60]
            break
    conf = None
    for nd, b in dn('ps3_conf'):
        if b == '确认发送' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            conf = True
            break
    return opt, conf


L = []
L.append('=== PS3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# ── ① steer 流程 ──────────────────────────────────────────────
new_session()
send(LONG)
time.sleep(3.0)
send('reply with exactly STEEROK')
time.sleep(2.5)
o1, c1 = choose_and_confirm('steer')
L.append('① steer 选项 = %r；确认 = %s' % (o1, c1))
time.sleep(25.0)
ts = [b[:130] for nd, b in dn('ps3_a') if b]
L.append('① 选择后（STEEROK / 队列 / 轮 相关）:')
for t in ts:
    if 'STEEROK' in t or '队列' in t or 'tok' in t or '轮' in t:
        L.append('   ' + t)
W.shot('ps3_01_steer')

# ── ② followUp 流程 ───────────────────────────────────────────
new_session()
send(LONG)
time.sleep(3.0)
send('reply with exactly FOLLOWOK')
time.sleep(2.5)
o2, c2 = choose_and_confirm('followUp')
L.append('② followUp 选项 = %r；确认 = %s' % (o2, c2))
time.sleep(4.0)
mid = [b[:130] for nd, b in dn('ps3_b') if b]
L.append('② 排队中（4s 后）:')
for t in mid:
    if 'FOLLOWOK' in t or '队列' in t or '待' in t or '排队' in t:
        L.append('   ' + t)
W.shot('ps3_02_queued')
time.sleep(40.0)
ts2 = [b[:130] for nd, b in dn('ps3_c') if b]
L.append('② 长输出结束后:')
for t in ts2:
    if 'FOLLOWOK' in t or '队列' in t or 'tok' in t:
        L.append('   ' + t)
W.shot('ps3_03_followup_done')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
