# -*- coding: utf-8 -*-
"""PB8（ISSUE-096 修复验证 + B14 严格验收）：重开 App ⇒ 陈旧 npmCommand 应被清理、引擎仍可启动。"""
import io
import json
import subprocess
import sys
import time

import tp
import pi

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pb8.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
SETTINGS = 'files/pihome/settings.json'


def raw(cmd):
    return subprocess.run([ADB, '-s', SERIAL, 'shell'] + cmd, capture_output=True, timeout=120).stdout.decode('utf-8', 'replace')


def settings():
    txt = subprocess.run([ADB, '-s', SERIAL, 'exec-out', 'run-as', PKG, 'cat', SETTINGS],
                         capture_output=True, timeout=120).stdout.decode('utf-8', 'replace')
    try:
        return json.loads(txt)
    except Exception as e:
        return {'(parse-error)': str(e)}


def entry_exists():
    out = raw(['run-as', PKG, 'ls', 'files/npm/bin/npm-cli.js'])
    return 'npm-cli.js' in out


def pi_pid():
    out = raw(['ps', '-A', '-o', 'PID,PPID,NAME'])
    for line in out.split('\n'):
        p = line.split()
        if len(p) >= 3 and p[2] == 'pi' and p[1] != '2':
            return p[0]
    return None


L = []
L.append('=== PB8 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
L.append('① 修复前状态：npm-cli.js 存在=%s；npmCommand=%r' % (entry_exists(), settings().get('npmCommand')))

pi.sh('am', 'force-stop', PKG)
time.sleep(2.5)
pi.sh('monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
time.sleep(22.0)
j = settings()
L.append('② 重开后（未点启动）：引擎 pid=%s（非空=可启动 ✓）' % pi_pid())
L.append('   npm-cli.js 存在=%s（空 npm.tgz ⇒ 仍应缺失）' % entry_exists())
L.append('   npmCommand=%r（None=陈旧键已被清理 ✓）' % j.get('npmCommand'))
L.append('   settings keys=%s' % sorted(j.keys()))
import w2_walkthrough as W
W.shot('pb8_01_after_fix')
L.append('③ 再等 6s 复核：npmCommand=%r；pid=%s' % (settings().get('npmCommand'), pi_pid()))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
