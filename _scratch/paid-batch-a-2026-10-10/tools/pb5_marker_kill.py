# -*- coding: utf-8 -*-
"""PB5（B5/B6 取证，debug+release 签名试验包）：
B5 = engine_active marker 的写/删时机 + 冷启动 autoResume；
B6 = 引擎运行中被 kill -9 → 自愈计数与恢复。
只读 App 私有目录的**状态文件**，不打印任何凭证。"""
import io
import re
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pb5.txt'
PKG = 'com.pipocket.pipoc'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def marker():
    """返回 (存在?, 内容前 40 字)。"""
    out = pi.sh('run-as', PKG, 'ls', 'files/engine_active')
    if 'No such file' in out or 'engine_active' not in out:
        return False, ''
    content = pi.sh('run-as', PKG, 'cat', 'files/engine_active').strip()
    return True, content[:40]


def engine_rows(tag):
    """引擎卡相关行：运行状态 + 自愈次数 + engine_active 标记行。"""
    rows = []
    for nd, b in dn(tag):
        if any(k in b for k in ('运行中', '已停止', '已自愈', 'engine_active')):
            rows.append(b[:110])
    return rows


def tap_text(needle, tag):
    for nd, b in dn(tag):
        if needle in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            return b[:24]
    return None


def engine_pids():
    out = pi.sh('ps', '-A')
    pids = []
    for line in out.split('\n'):
        if 'node' in line and PKG in line:
            parts = line.split()
            if len(parts) > 1 and parts[1].isdigit():
                pids.append(parts[1])
    return pids


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


L = []
L.append('=== PB5 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if not require_app():
    sys.exit(1)
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

pi.tap(95, 310, 1.8)
e, c = marker()
L.append('① 初始（引擎运行中）：marker 存在=%s 内容=%r' % (e, c))
L.append('   引擎卡 = %s' % engine_rows('pb5_0'))
L.append('   引擎进程 pid = %s' % engine_pids())

# ② 用户显式停止 ⇒ marker 应被删除
L.append('② 点「停止引擎」-> %r' % (tap_text('停止引擎', 'pb5_stop'),))
time.sleep(5.0)
e2, c2 = marker()
L.append('   停止后：marker 存在=%s（期望 False）' % e2)
L.append('   引擎卡 = %s' % engine_rows('pb5_1'))
W.shot('pb5_01_stopped')

# ③ 启动引擎 ⇒ marker 重新写入
L.append('③ 点「启动引擎」-> %r' % (tap_text('启动引擎', 'pb5_start'),))
time.sleep(14.0)
e3, c3 = marker()
L.append('   启动后：marker 存在=%s 内容=%r（期望 True + ISO 时间戳）' % (e3, c3))
L.append('   引擎卡 = %s' % engine_rows('pb5_2'))
L.append('   引擎进程 pid = %s' % engine_pids())

# ④ B6：kill -9 引擎进程 ⇒ 期望自愈（计数 +1、引擎回到运行中）、marker 保留
pids = engine_pids()
L.append('④ kill -9 pid=%s' % (pids,))
for p in pids:
    pi.sh('run-as', PKG, 'kill', '-9', p)
time.sleep(3.0)
L.append('   kill 后 3s：marker 存在=%s；pid=%s' % (marker()[0], engine_pids()))
time.sleep(20.0)
e4, c4 = marker()
L.append('   kill 后 23s：marker 存在=%s；pid=%s' % (e4, engine_pids()))
L.append('   引擎卡 = %s' % engine_rows('pb5_3'))
W.shot('pb5_02_after_kill')

# ⑤ B5 冷启动：marker 存在 + 引擎不在运行 ⇒ 重开自动拉起
pids2 = engine_pids()
for p in pids2:
    pi.sh('run-as', PKG, 'kill', '-9', p)
time.sleep(2.0)
pi.sh('am', 'force-stop', PKG)
time.sleep(2.0)
L.append('⑤ force-stop 前 marker 存在=%s；已杀 pid=%s' % (marker()[0], pids2))
pi.sh('monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
time.sleep(18.0)
require_app()
e5, c5 = marker()
L.append('   重开后：marker 存在=%s；pid=%s（非空=自动拉起成功）' % (e5, engine_pids()))
pi.tap(95, 310, 1.8)
L.append('   引擎卡 = %s' % engine_rows('pb5_4'))
W.shot('pb5_03_autoresume')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
