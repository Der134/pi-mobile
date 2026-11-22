# -*- coding: utf-8 -*-
"""PXC：A8 验证后的现场恢复 —— ① 恢复「所有文件访问」；② 工作区切回 pi agent/default；
③ 删掉导入测试目录与测试会话；④ 复核引擎运行与设备态。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxc.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'


def raw(*a):
    return subprocess.run([ADB, '-s', SER, 'shell', *a], capture_output=True, timeout=180).stdout.decode('utf-8', 'replace')


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def tap_text(tag, pats, exact=True):
    for nd, b in dn(tag):
        if nd is None or nd.get('clickable') != 'true':
            continue
        for p in pats:
            if (b.strip() == p) if exact else (p in b):
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return b[:36]
    return None


L = []
L.append('=== PXC 恢复 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))

# ① 恢复所有文件访问
raw('appops', 'set', '--uid', 'com.pipocket.pipoc', 'MANAGE_EXTERNAL_STORAGE', 'allow')
L.append('① appops = %s' % raw('appops', 'get', 'com.pipocket.pipoc', 'MANAGE_EXTERNAL_STORAGE').strip().replace('\n', ' | '))
time.sleep(1.5)

# ② 工作区切回 pi agent/default
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
pi.tap(95, 616, 2.0)
time.sleep(1.4)
hit = None
for nd, b in dn('pxc_chat'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        hit = b[:50]
        break
L.append('② 工作区卡 = %r' % (hit,))
time.sleep(2.2)
L.append('   最近 chip「default」= %r' % (tap_text('pxc_pick', ['default']),))
time.sleep(2.0)
L.append('   在当前目录新开会话 = %r' % (tap_text('pxc_pick2', ['在当前目录新开会话'], exact=False),))
time.sleep(4.0)
rows = [b[:70] for nd, b in dn('pxc_after') if nd is not None and '工作区' in b]
L.append('③ 切回后工作区行 = %s' % (rows[:3],))

# ④ 删测试物（导入目录 + Download 夹具）
raw('rm', '-rf', '/sdcard/Android/data/com.pipocket.pipoc/files/imported', '/sdcard/Download/saf-import-test')
L.append('④ 已删导入目录与夹具；残留检查 = %r' % (raw('ls', '/sdcard/Android/data/com.pipocket.pipoc/files/imported').strip(),))
L.append('   引擎卡 = %s' % ([b[:46] for nd, b in dn('pxc_eng') if '运行中' in b or '已停止' in b][:1],))
pi.rotate('landscape')
pi.restore_rotation()
L.append('   accel=%s' % raw('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1600])
