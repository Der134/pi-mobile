# -*- coding: utf-8 -*-
"""PW5：手机侧冒烟（零成本，只读式导航，不改任何设置）：覆盖安装前先记录版本，安装后逐页观察 + 语义审计。
用法：python pw5_phone_smoke.py            # 仅冒烟（假设已安装 v1.2.29）
      python pw5_phone_smoke.py --install  # 先覆盖安装 releases 里的当前包"""
import io
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

# 用手机 serial 的 pi 副本（避免动平板工具）
SRC = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools\pi.py'
DST = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\pi_phone.py'
s = io.open(SRC, encoding='utf-8').read()
io.open(DST, 'w', encoding='utf-8', newline='\n').write(
    s.replace("SERIAL = '02888C1205441540'", "SERIAL = '3B1647011PA00000'"))
sys.path.insert(0, os.path.dirname(DST))
import pi_phone as pi  # noqa: E402

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '3B1647011PA00000'
PKG = 'com.pipocket.pipoc'
SHOTS = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pw5.txt'
APK = r'F:\workspace\pi-mobile\pipocket\releases\pipocket-v1.2.29-arm64-release.apk'


def raw(*args):
    return subprocess.run([ADB, '-s', SER, 'shell', *args], capture_output=True, timeout=180).stdout.decode('utf-8', 'replace')


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump 失败 %s)' % e)]


def tap_text(label, tag):
    for nd, b in dn(tag):
        if nd is not None and b.strip() == label:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return list(nd['box'])
    return None


def ver():
    out = raw('dumpsys', 'package', PKG)
    m = re.search(r'versionName=(\S+)', out)
    c = re.search(r'versionCode=(\d+)', out)
    return (m.group(1) if m else '?'), (c.group(1) if c else '?')


L = []
L.append('=== PW5 手机冒烟 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
L.append('安装前版本 = %s' % (ver(),))

if '--install' in sys.argv:
    r = subprocess.run([ADB, '-s', SER, 'install', '-r', APK], capture_output=True, timeout=600)
    L.append('install -r => %s' % r.stdout.decode('utf-8', 'replace').strip().splitlines()[-1:])
    time.sleep(3)
L.append('安装后版本 = %s' % (ver(),))
L.append('屏尺寸 = %s；accel=%s' % (raw('wm', 'size').strip(),
                                raw('settings', 'get', 'system', 'accelerometer_rotation').strip()))

# 启动
pi.sh('monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
time.sleep(12)
L.append('前台 = %s' % pi.focused())
time.sleep(3)
img = pi.shot('phone_00_launch')
L.append('启动截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))

# 逐页：按文本导航 + 语义审计（口径同 A7：text/content-desc/hint 任一即算可朗读）
for label in ('引擎', '会话', '聊天', '设置'):
    box = tap_text(label, 'pw5_nav_%s' % label)
    time.sleep(1.6)
    xml = pi.dump('pw5_page_%s' % label)
    nodes = re.findall(r'<node[^>]*>', xml)
    click = un = 0
    det = []
    for t in nodes:
        a = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', t))
        if a.get('clickable') != 'true':
            continue
        click += 1
        if not (a.get('text') or a.get('content-desc') or a.get('hint')):
            un += 1
            det.append(a.get('class', '').split('.')[-1])
    img = pi.shot('phone_01_%s' % label)
    key = [b for nd, b in dn('pw5_rows_%s' % label)
           if any(k in b for k in ('运行中', '已停止', '自动压缩', '诊断', '全部工作区', '当前工作区'))][:4]
    L.append('%s：导航=%s；尺寸=%s 非白=%.4f；可点 %d / 无标签 %d %s；关键行=%s'
             % (label, box, img.size, pi.nonwhite(img), click, un, det[:3], key))

# 回桌面，恢复原状态
raw('input', 'keyevent', '3')
time.sleep(1)
L.append('收尾前台 = %s' % pi.focused())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
