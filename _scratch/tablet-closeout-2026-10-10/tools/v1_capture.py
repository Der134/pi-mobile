# -*- coding: utf-8 -*-
"""V1：修复后真机抓图 —— 19/20/21/22 四套 + 一条含工具卡的会话（徽标取证）。"""
import time

import tp
import pi
import r2_themes as R


def rail(label):
    xml = pi.dump('v1_rail')
    for nd in pi.clickables(xml):
        d = R.norm(nd.get('content-desc')).strip()
        w, h = nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def open_tool_session():
    """会话栏里找一条「Use the bash tool…」的会话并打开（含工具卡）。"""
    rail('会话')
    xml = pi.dump('v1_sessions')
    for nd in pi.clickables(xml):
        d = R.norm(nd.get('content-desc')) + R.norm(nd.get('text'))
        if 'Use the bash tool' in d:
            pi.tap(nd['cx'], nd['cy'], 2.5)
            tp.log('opened session: %r box=%s' % (d[:50], nd['box']))
            return True
    tp.log('!! 未找到含工具卡的会话')
    return False


def main():
    tp.log('=== V1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    tp.log('shot_size=%s' % (pi.rotate('landscape'),))
    for n, dark in ((22, True), (21, False), (19, None), (20, None)):
        ok, why = R.select(n, dark)
        tp.log('select %02d dark=%s -> %s (%s)' % (n, dark, ok, why))
        if not ok:
            continue
        rail('聊天')
        img, p = tp.shot('post_L%02d_%s_4pane' % (n, 'dark' if dark else ('light' if dark is False else 'fixed')))
        tp.log('  shot=%s size=%s nonwhite=%s' % (p, img.size, pi.nonwhite(img)))
    # 工具卡徽标（21 主题下）
    R.select(21, False)
    rail('聊天')
    if open_tool_session():
        img, p = tp.shot('post_toolcard_21')
        tp.log('tool card shot=%s focus=%s' % (p, pi.focused().split('/')[-1]))
    tp.log('done')


main()
