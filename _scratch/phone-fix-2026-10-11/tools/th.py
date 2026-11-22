# -*- coding: utf-8 -*-
"""平板侧共用工具（复用 scheme-sweep 的 pi.py；前台安全门 + UTF-8 日志）。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11'
pi.SHOTS = os.path.join(OUT, 'shots')   # 截图落到本轮证据目录
os.makedirs(pi.SHOTS, exist_ok=True)
SC = pi.SCALE
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def save(name='tablet.txt'):
    with io.open(os.path.join(OUT, name), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')


def assert_fg(tag=''):
    f = pi.focused()
    if pi.PKG not in f:
        raise SystemExit('FOREGROUND-FAIL[%s]: %s' % (tag, f))
    return f


def nodes(xml):
    return pi.nodes(xml)


def find(xml, key, clickable=None, region=None):
    out = []
    for n in nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if key in blob:
            if region:
                x1, y1, x2, y2 = region
                if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                    continue
            out.append(n)
    return out


def tap(n, wait=1.6):
    pi.tap(n['cx'], n['cy'], wait)


def swipe(x1, y1, x2, y2, ms=400, wait=0.9):
    pi.swipe(x1, y1, x2, y2, ms, wait)


def desc_lines(n):
    return (n.get('content-desc') or '').replace('\n', ' | ')


def dump_clickables(xml, limit=40):
    for n in nodes(xml):
        if n.get('clickable') != 'true':
            continue
        log('  box=%-28s cx=%4d cy=%4d desc=%r' % (n['box'], n['cx'], n['cy'], desc_lines(n)[:90]))
        limit -= 1
        if limit <= 0:
            return
