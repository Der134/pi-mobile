# -*- coding: utf-8 -*-
"""W2：平板竖/横整页走查（**禁用 BACK**：设置页按 BACK 会退出 App，2026-10-10 实测两次）。

- rail 定位：desc/text 前缀匹配，取面积最小的可点节点（避免命中大容器）。
- 设置页左导航：前缀匹配（dump 里标签后带条目数，如「压缩与重试 5」）。
- 资源页为推入子页 ⇒ 走完用 `am force-stop` + 重新拉起回到干净状态（不用 BACK）。
"""
import time

import tp
import pi
import r2_themes as R

PKG = pi.PKG


def smallest_match(xml, label, region=None, maxarea=None):
    best = None
    for nd in pi.clickables(xml):
        d = R.norm(nd.get('content-desc')).strip() or R.norm(nd.get('text')).strip()
        if not d.startswith(label):
            continue
        if region:
            x1, y1, x2, y2 = region
            if not (x1 <= nd['cx'] <= x2 and y1 <= nd['cy'] <= y2):
                continue
        a = (nd['box'][2] - nd['box'][0]) * (nd['box'][3] - nd['box'][1])
        if maxarea and a > maxarea:
            continue
        if best is None or a < best[0]:
            best = (a, nd)
    return best[1] if best else None


def tap_label(label, region=None, wait=1.6, maxarea=None):
    xml = pi.dump('w2_find')
    nd = smallest_match(xml, label, region, maxarea)
    if nd is None:
        return False, None
    pi.tap(nd['cx'], nd['cy'], wait)
    return True, nd['box']


def shot(tag):
    img, p = tp.shot(tag)
    nw = pi.nonwhite(img)
    tp.log('%-38s size=%s nonwhite=%s %s' % (tag, img.size, nw, 'OK' if nw > 0.02 else '!! 空白'))
    return nw


def fresh_app():
    pi.sh('am', 'force-stop', PKG)
    time.sleep(1.2)
    pi.awake_foreground()
    time.sleep(1.0)


def walk(orient):
    tp.log('--- %s ---' % orient)
    tp.log('shot_size=%s' % (pi.rotate(orient),))
    fresh_app()
    for page in ('引擎', '会话', '聊天', '设置'):
        ok, box = tap_label(page, maxarea=400 * 400)
        tp.log('  rail %r -> %s %s' % (page, ok, box))
        shot('w2_%s_%s' % (orient[:4], page))
    for nav in ('压缩与重试', 'MCP 协议生态', '扩展与技能', '供应商凭证', '外观', '关于'):
        ok, box = tap_label(nav, region=(100, 200, 1000, 2300), maxarea=900 * 220)
        tp.log('  nav %r -> %s %s' % (nav, ok, box))
        if ok:
            shot('w2_%s_set_%s' % (orient[:4], nav))
    # 资源页
    tap_label('扩展与技能', region=(100, 200, 1000, 2300), maxarea=900 * 220)
    ok, box = tap_label('资源', region=(900, 200, 3200, 2200), maxarea=900 * 200)
    tp.log('  resource entry -> %s %s' % (ok, box))
    if ok:
        shot('w2_%s_resources' % orient[:4])
    # 供应商页（另一条推入子页，验证可达）
    fresh_app()
    tap_label('设置', maxarea=400 * 400)
    ok, box = tap_label('供应商凭证', region=(100, 200, 1000, 2300), maxarea=900 * 220)
    if ok:
        it, bx = tap_label('配置', region=(900, 200, 3200, 2200), maxarea=900 * 200)
        tp.log('  provider 配置 -> %s %s' % (it, bx))
        shot('w2_%s_providers' % orient[:4])


if __name__ == '__main__':
    tp.log('=== W2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    walk('landscape')
    walk('portrait')
    pi.rotate('landscape')
    fresh_app()
    tp.log('done')
