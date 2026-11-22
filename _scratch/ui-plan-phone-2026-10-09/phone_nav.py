# -*- coding: utf-8 -*-
"""手机线：用更正后的坐标导航到主题选择器 → 选 21 亮色 → 校验。每步 dump 确认（MEMORY §3 纪律）。"""
import re
import subprocess
import sys
import time

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
S = '3B1647011PA00000'
OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-phone-2026-10-09'


def sh(*a):
    r = subprocess.run([ADB, '-s', S] + list(a), capture_output=True)
    return (r.stdout or b'').decode('utf-8', 'replace')


def tap(x, y, w=2.2):
    sh('shell', 'input', 'tap', str(x), str(y))
    time.sleep(w)


def dump(tag):
    sh('shell', 'uiautomator', 'dump', '/sdcard/%s.xml' % tag)
    return sh('shell', 'cat', '/sdcard/%s.xml' % tag)


def labels(xml, limit=10):
    out = []
    for n in re.findall(r'<node[^>]*>', xml):
        d = re.search(r'content-desc="([^"]*)"', n)
        t = re.search(r'text="([^"]*)"', n)
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', n)
        lab = (d.group(1) if d else '') or (t.group(1) if t else '')
        if lab and b and 'clickable="true"' in n:
            out.append((lab.replace('\n', '·')[:26], b.groups()))
    return out[:limit]


print('① 底部导航「设置」(1260,2924)')
tap(1260, 2924)
x1 = dump('s1')
print('   含「外观」:', '外观' in x1, '| 含「选择主题」:', '选择主题' in x1)
if '外观' not in x1:
    print('   可见可点:', labels(x1))

print('② 设置左导航「外观」(260,2329)')
tap(260, 2329)
x2 = dump('s2')
print('   含「选择主题」:', '选择主题' in x2)
if '选择主题' not in x2:
    print('   可见可点:', labels(x2))

print('③ 「选择主题」(1060,900)')
tap(1060, 900, 3.0)
x3 = dump('s3')
cards = sorted(set(re.findall(r'content-desc="((?:0[1-9]|1[0-9]|2[0-2])[^"]{0,30})"', x3)))
print('   主题卡数:', len(cards), '| 前 6:', cards[:6])
c21 = [c for c in cards if c.startswith('21')]
print('   21 卡:', c21)
if not cards:
    print('   可见可点:', labels(x3, 12))
