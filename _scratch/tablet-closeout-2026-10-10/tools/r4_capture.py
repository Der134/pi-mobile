# -*- coding: utf-8 -*-
"""R4：横屏抓 19/20/21(亮)/22(暗) 的 4pane；**禁用 BACK**（设置页按 BACK 会退出 App，已实测）。

rail 标定（横屏，3200x2136）：设置 (95,772) / 聊天 (95,616)；均取自 uiautomator dump。
"""
import time

import tp
import pi
import r2_themes as R

RAIL_CHAT = None      # 运行时由 dump 定位


def rail_chat():
    """点击 rail 的「聊天」项（每次先 dump）。"""
    xml = pi.dump('r4_rail')
    best = None
    for nd in pi.clickables(xml):
        d = R.norm(nd.get('content-desc')).strip()
        w, h = nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]
        if w < 300 and h < 300 and d.startswith('聊天'):
            best = nd
            break
    if best is None:
        tp.log('!! rail 聊天 未定位')
        return False
    pi.tap(best['cx'], best['cy'], 1.8)
    return True


def theme_name():
    pi.tap(95, 772, 1.8)                     # rail 设置（横屏）
    xml = pi.dump('r4_theme')
    got = ''
    for node in pi.nodes(xml):
        d = ((node.get('content-desc') or '') + (node.get('text') or '')).replace('&#10;', ' ')
        if 'App 主题' in d:
            got = d.strip()
            break
    rail_chat()                              # 不用 BACK（会退出 App）
    return got


def main():
    tp.log('=== R4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    tp.log('shot_size(landscape)=%s' % (pi.rotate('landscape'),))
    for n, dark in ((19, None), (20, None), (22, True), (21, False)):
        ok, why = R.select(n, dark)
        tp.log('select %02d dark=%s -> %s (%s)' % (n, dark, ok, why))
        if not ok:
            continue
        nm = theme_name()
        tp.log('  verify: %r' % nm[:80])
        rail_chat()
        img, p = tp.shot('L%02d_%s_4pane' % (n, 'dark' if dark else ('light' if dark is False else 'fixed')))
        tp.log('  shot=%s focus=%s size=%s nonwhite=%s' % (
            p, pi.focused().split('/')[-1], img.size, pi.nonwhite(img)))
    tp.log('final theme name: %r' % theme_name()[:60])


main()
