# -*- coding: utf-8 -*-
"""PX2（A8 导入流程·阶段B）：引擎页点「工作区」卡 → 目录浏览器 → 「免授权：导入系统目录」→ 「开始导入」
→ SAF 选择器 → dump（不盲点）。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\px2.txt'
PKG = 'com.pipocket.pipoc'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def tap_contains(needle, tag, need_clickable=True):
    for nd, b in dn(tag):
        if nd is None or needle not in b:
            continue
        if need_clickable and nd.get('clickable') != 'true':
            continue
        pi.tap(nd['cx'], nd['cy'], 1.8)
        return (list(nd['box']), b[:50])
    return None


def tap_exact(text, tag):
    for nd, b in dn(tag):
        if nd is not None and b.strip() == text:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return list(nd['box'])
    return None


L = []
L.append('=== PX2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
L.append('前台 = %s' % pi.focused())

pi.tap(95, 310, 2.0)
# 找「工作区」相关可点节点（可能是整卡或路径文本）
cands = [(nd, b) for nd, b in dn('px2_eng') if nd is not None and '工作区' in b]
L.append('含「工作区」节点 %d 个：' % len(cands))
for nd, b in cands[:6]:
    L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:60]))
hit = tap_contains('工作区', 'px2_eng2')
L.append('点工作区卡 = %r' % (hit,))
time.sleep(2.2)
L.append('浏览器页（找「免授权：导入系统目录」）：')
rows = [(nd, b) for nd, b in dn('px2_picker') if nd is not None and b.strip()]
for nd, b in rows[:14]:
    L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:60]))
L.append('点导入入口 = %r' % (tap_contains('导入系统目录', 'px2_picker2'),))
time.sleep(1.6)
L.append('弹窗（找「开始导入」）= %r' % (tap_exact('开始导入', 'px2_dlg'),))
time.sleep(4.0)
L.append('等待后前台 = %s' % pi.focused())
img = pi.shot('px2_01_saf')
L.append('截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
