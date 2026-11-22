# -*- coding: utf-8 -*-
"""QP1：把平板停回「引擎」页（静置页）并做最后一次状态快照。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qp1.txt'


def raw(*a):
    return subprocess.run([ADB, '-s', SER, 'shell', *a], capture_output=True, timeout=300).stdout.decode('utf-8', 'replace')


pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
try:
    pi.tap(95, 310, 1.8)
except Exception as e:
    print('tap 失败', e)
time.sleep(1.2)
img = pi.shot('qp1_final_engine')
lines = ['=== QP1 终态 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'),
         '前台 = %s' % pi.focused(),
         '尺寸 = %s；accel=%s' % (pi.shot_size(), raw('settings', 'get', 'system', 'accelerometer_rotation').strip()),
         '版本 = %s' % raw('dumpsys', 'package', PKG).split('versionName=')[1].split('\n')[0].strip(),
         '截图非白 = %.4f（qp1_final_engine.png）' % pi.nonwhite(img)]
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
print('\n'.join(lines).encode('unicode_escape').decode('ascii'))
