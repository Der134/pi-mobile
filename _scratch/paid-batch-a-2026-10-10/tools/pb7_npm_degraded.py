# -*- coding: utf-8 -*-
"""PB7（B14 取证，试验包）：
① 基线：`files/npm/bin/npm-cli.js` 存在 ⇒ settings.json 有 npmCommand（只打印该字段）
② 删 `files/npm` + JSON 安全地摘掉 npmCommand 键（模拟"干净安装 + 漏打 npm.tgz"）
③ 重开 App（不点启动）⇒ 验收：a) 引擎可启动（pid 存在）b) **无 npmCommand 注入**
④ 附带观察：入口缺失但键已存在时是否被清理（陈旧路径问题）"""
import hashlib
import io
import json
import os
import subprocess
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pb7.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
SETTINGS = 'files/pihome/settings.json'
TMP_REMOTE = '/data/local/tmp/settings_stripped.json'
TMP_LOCAL = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\settings_stripped.json'


def raw(cmd):
    return subprocess.run([ADB, '-s', SERIAL, 'shell'] + cmd, capture_output=True, timeout=120).stdout.decode('utf-8', 'replace')


def run_as(*args):
    return raw(['run-as', PKG] + list(args))


def settings_text():
    return subprocess.run([ADB, '-s', SERIAL, 'exec-out', 'run-as', PKG, 'cat', SETTINGS],
                          capture_output=True, timeout=120).stdout.decode('utf-8', 'replace')


def npm_field(txt):
    try:
        j = json.loads(txt)
        v = j.get('npmCommand')
        return v if v is not None else None
    except Exception as e:
        return '(JSON 解析失败 %s)' % e


def npm_entry_exists():
    out = run_as('ls', 'files/npm/bin/npm-cli.js')
    return 'npm-cli.js' in out


def pi_pid():
    out = raw(['ps', '-A', '-o', 'PID,PPID,NAME'])
    for line in out.split('\n'):
        p = line.split()
        if len(p) >= 3 and p[2] == 'pi' and p[1] != '2':
            return p[0]
    return None


L = []
L.append('=== PB7 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

t0 = settings_text()
L.append('① 基线：npm-cli.js 存在=%s；npmCommand=%r；settings sha256=%s' % (
    npm_entry_exists(), npm_field(t0), hashlib.sha256(t0.encode()).hexdigest()[:16]))

# ② 删 npm 目录 + 摘掉 npmCommand 键（JSON 安全：在宿主机改好后推回）
run_as('rm', '-rf', 'files/npm')
L.append('② 已删 files/npm；npm-cli.js 存在=%s' % npm_entry_exists())
try:
    j = json.loads(t0)
    had = j.pop('npmCommand', None)
    io.open(TMP_LOCAL, 'w', encoding='utf-8', newline='\n').write(json.dumps(j, ensure_ascii=False))
    L.append('   摘键前 npmCommand=%r（**陈旧键是否被清理**：见 ③）' % (had,))
    subprocess.run([ADB, '-s', SERIAL, 'push', TMP_LOCAL, TMP_REMOTE], capture_output=True, timeout=120)
    out = run_as('sh', '-c', 'cat %s > %s' % (TMP_REMOTE, SETTINGS))
    L.append('   写回 settings.json：%r' % (out.strip()[:60],))
    t1 = settings_text()
    L.append('   摘键后 npmCommand=%r；sha=%s' % (npm_field(t1), hashlib.sha256(t1.encode()).hexdigest()[:16]))
except Exception as e:
    L.append('   !! 摘键失败：%s' % e)

# ③ 重开 App（不点启动；marker 存在 ⇒ autoResume ⇒ start() 里会跑 _injectNpmCommand）
pi.sh('am', 'force-stop', PKG)
time.sleep(2.5)
pi.sh('monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
time.sleep(20.0)
pid = pi_pid()
t2 = settings_text()
L.append('③ 重开后（未点启动）：引擎 pid=%s（非空=可启动 ✓）；npmCommand=%r（None=未注入 ✓）' % (pid, npm_field(t2)))
L.append('   settings sha=%s' % hashlib.sha256(t2.encode()).hexdigest()[:16])
W.shot('pb7_01_nonpm')

# ④ 再观察一次：入口缺失 + 键不存在 ⇒ 多等一轮看是否被注入（应保持 None）
time.sleep(5.0)
t3 = settings_text()
L.append('④ +5s 复核：npmCommand=%r（应保持 None）；pid=%s' % (npm_field(t3), pi_pid()))
run_as('rm', '-f', TMP_REMOTE)
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
