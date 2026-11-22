# -*- coding: utf-8 -*-
"""QL2：实验 —— 点「显示根目录」后 dump（看根列表条目是否有标签），并打印**全部**非空标签节点。"""
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'


def sh(cmd):
    return subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=300).stdout.decode('utf-8', 'replace')


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


print('前台 =', pi.focused())
rows = dn('ql2_before')
print('--- 当前全部非空标签节点（含 clickable/box）---')
for nd, b in rows:
    if nd is not None and b.strip():
        print('   %-38s clickable=%-5s %s' % (str(list(nd['box'])), nd.get('clickable'), b[:46]))
print('节点总数 =', len(rows), '；非空 =', len([1 for nd, b in rows if nd is not None and b.strip()]))

# 点「显示根目录」
for nd, b in rows:
    if nd is not None and b.strip() == '显示根目录' and nd.get('clickable') == 'true':
        pi.tap(nd['cx'], nd['cy'], 2.0)
        print('已点「显示根目录」', list(nd['box']))
        break
time.sleep(2.0)
rows2 = dn('ql2_after')
print('--- 点后非空标签节点 ---')
for nd, b in rows2:
    if nd is not None and b.strip():
        print('   %-38s clickable=%-5s %s' % (str(list(nd['box'])), nd.get('clickable'), b[:46]))
print('点后非空 =', len([1 for nd, b in rows2 if nd is not None and b.strip()]))
pi.shot('ql2_after_roots')
