# -*- coding: utf-8 -*-
"""PB6：B6 自愈（kill -9 引擎进程 → 期望退避自愈、计数 +1、marker 保留）+ B5 冷启动自动拉起。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pb6.txt'
PKG = 'com.pipocket.pipoc'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def marker():
    out = pi.sh('run-as', PKG, 'ls', 'files/engine_active')
    if 'engine_active' not in out:
        return False, ''
    return True, pi.sh('run-as', PKG, 'cat', 'files/engine_active').strip()[:32]


def pi_pid():
    """引擎进程（NAME 恰为 pi，父进程是 App）。"""
    out = pi.sh('ps', '-A', '-o', 'PID,PPID,NAME')
    for line in out.split('\n'):
        parts = line.split()
        if len(parts) >= 3 and parts[2] == 'pi' and parts[1] != '2':
            return parts[0]
    return None


def self_heal_count(tag):
    for nd, b in dn(tag):
        m = [x for x in b.split('·') if '已自愈' in x]
        if m:
            return m[0].strip()[:20]
    return '?'


def engine_state(tag):
    for nd, b in dn(tag):
        if b.startswith('引擎运行中') or b.startswith('引擎已停止'):
            return b[:20]
    return '?'


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


L = []
L.append('=== PB6 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if not require_app():
    sys.exit(1)
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

pi.tap(95, 310, 1.8)
L.append('① 基线：marker=%s 内容=%r；引擎 pid=%s；状态=%s；自愈=%s' % (
    marker()[0], marker()[1], pi_pid(), engine_state('pb6_0'), self_heal_count('pb6_0')))

# ② B6：kill -9 引擎进程
p = pi_pid()
L.append('② 杀引擎 pid=%s -> %r' % (p, pi.sh('run-as', PKG, 'kill', '-9', p) if p else 'no-pid'))
time.sleep(2.0)
L.append('   +2s：pid=%s（期望 None）；marker=%s' % (pi_pid(), marker()[0]))
time.sleep(6.0)
L.append('   +8s：pid=%s' % pi_pid())
time.sleep(18.0)
L.append('   +26s：pid=%s（非空=自愈成功）' % pi_pid())
pi.tap(95, 310, 1.8)
L.append('   引擎卡：状态=%s；自愈=%s；marker=%s' % (
    engine_state('pb6_1'), self_heal_count('pb6_1'), marker()[0]))
W.shot('pb6_01_selfheal')

# ③ B5 冷启动：先杀引擎，再 force-stop App，重开（不点启动）
p2 = pi_pid()
if p2:
    pi.sh('run-as', PKG, 'kill', '-9', p2)
time.sleep(2.0)
L.append('③ 杀引擎 pid=%s；force-stop 前 marker=%s；pid=%s' % (p2, marker()[0], pi_pid()))
pi.sh('am', 'force-stop', PKG)
time.sleep(2.5)
L.append('   force-stop 后：pid=%s（期望 None）' % pi_pid())
pi.sh('monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
time.sleep(20.0)
require_app()
L.append('   重开后（未点启动）：pid=%s（非空=autoResume 成功）；marker=%s' % (pi_pid(), marker()[0]))
pi.tap(95, 310, 1.8)
L.append('   引擎卡：状态=%s；自愈=%s' % (engine_state('pb6_2'), self_heal_count('pb6_2')))
W.shot('pb6_02_autoresume')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
