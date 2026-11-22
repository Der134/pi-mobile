# -*- coding: utf-8 -*-
"""PZ1：竖屏标定 —— 切竖屏并 dump 底部导航 / 设置入口 / 主题选择器（用于随后 22 套抽样）。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pz1.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


L = []
L.append('=== PZ1 竖屏标定 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
for _ in range(4):
    if pi.shot_size() == (2136, 3200):
        break
    pi.rotate('portrait')
    time.sleep(1.5)
L.append('尺寸 = %s；前台 = %s' % (pi.shot_size(), pi.focused()))
img = pi.shot('pz1_00_portrait')
L.append('截图非白 = %.4f' % pi.nonwhite(img))

rows = [(nd, b) for nd, b in dn('pz1_nav') if nd is not None and b.strip()]
L.append('当前页节点（前 20）：')
for nd, b in rows[:20]:
    L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:56]))

# 底部导航项（y > 80% 高度）
L.append('底部导航候选（y>2700）：')
for nd, b in rows:
    if nd['box'][1] > 2700 and b:
        L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:40]))

# 打开设置 → 外观 → 选择主题
hit = None
for nd, b in dn('pz1_nav2'):
    if nd is not None and b.strip() == '设置' and nd['box'][1] > 2600:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        hit = list(nd['box'])
        break
L.append('点设置（底部导航）= %r' % (hit,))
time.sleep(1.6)
app = None
for nd, b in dn('pz1_set'):
    if nd is not None and b.startswith('外观'):
        pi.tap(nd['cx'], nd['cy'], 1.6)
        app = list(nd['box'])
        break
L.append('点「外观」= %r' % (app,))
time.sleep(1.2)
sel = None
for nd, b in dn('pz1_app'):
    if nd is not None and '选择主题' in b:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        sel = list(nd['box'])
        break
L.append('点「选择主题」= %r' % (sel,))
time.sleep(1.8)
img = pi.shot('pz1_01_picker_portrait')
L.append('选择器截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
L.append('选择器节点（前 22）：')
for nd, b in [(nd, b) for nd, b in dn('pz1_pick') if nd is not None and b.strip()][:22]:
    L.append('   %-40s %s' % (str(list(nd['box'])), b[:56]))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2600])
