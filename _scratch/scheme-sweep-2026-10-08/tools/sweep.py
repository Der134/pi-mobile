# -*- coding: utf-8 -*-
"""逐套抓取平板三视口（wide_4pane / wide_engine / portrait）。

用法：
  python sweep.py one <NN>      抓一套（含切主题 + canvas 反查）
  python sweep.py all [from]    抓 05..22（或指定起点）
  python sweep.py resume        跳过已有三视口的套，抓剩余
"""
import io
import os
import sys
import time

import pi
import pick

LOG = os.path.join(pi.OUT, 'SWEEP-LOG.md')


def log(m):
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(m + '\n')
    print(m.encode('ascii', 'replace').decode('ascii'))


def rail_tap(label, wait=1.6):
    """按 dump 定位 rail 项（宽 < 260px 的可点节点）并点击。"""
    xml = pi.dump('rail')
    cands = []
    for n in pi.clickables(xml):
        d = (n.get('content-desc') or '').strip()
        w = n['box'][2] - n['box'][0]
        h = n['box'][3] - n['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            cands.append(n)
    if not cands:
        log('!! rail 未找到 %s' % label)
        return False
    n = cands[0]
    pi.tap(n['cx'], n['cy'], wait)
    return True


def ensure_landscape():
    for _ in range(3):
        if pi.rotate('landscape') == pi.LAND:
            return True
    return False


def ensure_portrait():
    for _ in range(3):
        if pi.rotate('portrait') == pi.PORT:
            return True
    return False


def capdir(n):
    """本轮抓图落点：默认 <NN>-<id>/；PHASE=post|check 时落 <NN>-<id>/<PHASE>/（保留历史轮次）。"""
    d = pi.outdir(n)
    if PHASE:
        d = os.path.join(d, PHASE)
        os.makedirs(d, exist_ok=True)
    return d


def capture(n, force=False):
    d = capdir(n)
    need = ['wide_4pane.png', 'wide_engine.png', 'portrait.png']
    if not force and all(os.path.exists(os.path.join(d, f)) for f in need):
        log('%02d skip (已有三视口)' % n)
        return True
    s = pi.spec(n)
    log('=== %02d %s (%s) ===' % (n, s['id'], s['nameEn']))
    pi.awake_foreground()
    if not pick.select(n):
        log('%02d !! 主题切换失败' % n)
        return False
    log('%02d theme ok' % n)
    tag = os.path.relpath(d, pi.OUT)

    # --- 横屏 ---
    if not ensure_landscape():
        log('%02d !! 横屏失败 size=%s' % (n, pi.size()))
        return False
    rail_tap('聊天')
    img = pi.shot('wide_4pane.png', tag=tag)
    log('%02d wide_4pane %s nonwhite=%.4f' % (n, img.size, pi.nonwhite(img)))
    rail_tap('引擎', 2.0)
    img = pi.shot('wide_engine.png', tag=tag)
    log('%02d wide_engine %s nonwhite=%.4f' % (n, img.size, pi.nonwhite(img)))

    # --- 竖屏（引擎页）---
    if not ensure_portrait():
        log('%02d !! 竖屏失败 size=%s' % (n, pi.size()))
        return False
    rail_tap('引擎', 2.0)
    img = pi.shot('portrait.png', tag=tag)
    log('%02d portrait %s nonwhite=%.4f' % (n, img.size, pi.nonwhite(img)))

    ensure_landscape()
    return True


if __name__ == '__main__':
    args = [a for a in sys.argv[1:]]
    PHASE = ''
    for tag in ('post', 'check'):
        if tag in args:
            PHASE = tag
            args.remove(tag)
    cmd = args[0] if args else 'resume'
    if cmd == 'one':
        ok = capture(int(args[1]), force=True)
        log('one -> %s' % ok)
    elif cmd == 'all':
        start = int(args[1]) if len(args) > 1 else 5
        for n in range(start, 23):
            try:
                capture(n)
            except Exception as e:                      # noqa: BLE001
                log('%02d EXC %r' % (n, e))
    else:
        for n in pi.SWEEP:
            try:
                capture(n)
            except Exception as e:                      # noqa: BLE001
                log('%02d EXC %r' % (n, e))
    log('SWEEP DONE (phase=%s)' % (PHASE or 'pre'))
