# -*- coding: utf-8 -*-
"""PX3：滚动引擎页找「工作区」卡 → 点它 → 目录浏览器 → 导入入口 → 确认 → SAF 选择器 dump。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\px3.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


L = []
L.append('=== PX3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
pi.tap(95, 310, 2.0)

hit = None
for i in range(3):
    cands = [(nd, b) for nd, b in dn('px3_eng%d' % i) if nd is not None and ('工作区' in b or '/storage/emulated' in b)]
    L.append('第%d 屏：含工作区/路径节点 %d 个' % (i + 1, len(cands)))
    for nd, b in cands[:4]:
        L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:70]))
    if cands:
        nd = cands[0][0]
        pi.tap(nd['cx'], nd['cy'], 2.0)
        hit = (list(nd['box']), cands[0][1][:40])
        break
    pi.swipe(1600, 1500, 1600, 800, 300, 1.0)
    time.sleep(1.2)
L.append('点中 = %r' % (hit,))
time.sleep(2.0)
L.append('前台（应为 App 内推入的浏览器页）= %s' % pi.focused())
rows = [(nd, b) for nd, b in dn('px3_page') if nd is not None and b.strip()]
L.append('当前页节点（前 12）：')
for nd, b in rows[:12]:
    L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:60]))
# 找导入入口
tap = None
for nd, b in dn('px3_page2'):
    if nd is not None and '导入系统目录' in b:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        tap = b[:40]
        break
L.append('点导入入口 = %r' % (tap,))
time.sleep(1.6)
L.append('弹窗开始导入 = %r' % ([b[:20] for nd, b in dn('px3_dlg') if nd is not None and '开始导入' in b],))
for nd, b in dn('px3_dlg2'):
    if nd is not None and b.strip() == '开始导入':
        pi.tap(nd['cx'], nd['cy'], 1.8)
        break
time.sleep(4.0)
L.append('等待后前台 = %s' % pi.focused())
img = pi.shot('px3_01_saf')
L.append('截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
saf = [(nd, b) for nd, b in dn('px3_saf') if nd is not None and b.strip()]
L.append('SAF 节点 %d（前 20）：' % len(saf))
for nd, b in saf[:20]:
    L.append('   %-40s %s' % (str(list(nd['box'])), b[:60]))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2400])
