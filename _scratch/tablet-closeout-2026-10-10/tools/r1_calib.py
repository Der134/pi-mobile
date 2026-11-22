# -*- coding: utf-8 -*-
"""R1：打开主题选择器并 dump 全结构（标定用）。"""
import re
import sys
import time

import tp
import pi

RAIL_SETTINGS = (95, 772)


def main():
    tp.log('=== R1 选择器标定 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    tp.log('focused_before=%r' % pi.focused())
    tp.log('rotation/shot_size=%s' % (pi.shot_size(),))

    ok = pi.awake_foreground()
    tp.log('awake+foreground=%s focused=%r' % (ok, pi.focused()))
    img, p = tp.shot('r1_00_home')
    tp.log('home shot=%s size=%s nonwhite=%s' % (p, img.size, pi.nonwhite(img)))

    # 设置页
    pi.tap(*RAIL_SETTINGS, 1.8)
    xml = tp.dump('r1_settings')
    tp.log('settings focused=%r' % pi.focused())
    navs = [(n['box'], (n.get('content-desc') or n.get('text') or '')[:30])
            for n in tp.all_clickable(xml)]
    tp.log('settings clickables(%d):' % len(navs))
    for b, d in navs:
        tp.log('   %s %r' % (b, d))

    # 外观
    nav = tp.find(xml, '外观', region=(0, 300, 900, 2136))
    if not nav:
        tp.log('!! 未找到「外观」')
        return
    tp.log('外观 node=%s' % (nav[0]['box'],))
    pi.tap(nav[0]['cx'], nav[0]['cy'], 1.5)
    xml2 = tp.dump('r1_appearance')
    btn = tp.find(xml2, '选择主题')
    if not btn:
        tp.log('!! 未找到「选择主题」; appearance clickables:')
        for n in tp.all_clickable(xml2):
            tp.log('   %s %r' % (n['box'], (n.get('content-desc') or n.get('text') or '')[:40]))
        return
    tp.log('选择主题 node=%s' % (btn[0]['box'],))
    pi.tap(btn[0]['cx'], btn[0]['cy'], 2.0)

    xml3 = tp.dump('r1_sheet')
    img3, p3 = tp.shot('r1_sheet')
    tp.log('sheet shot=%s nonwhite=%s' % (p3, pi.nonwhite(img3)))

    # 分区控件
    for lab in ('浅色', '深色', '跟随系统'):
        n = tp.brightness_opt(xml3, lab)
        tp.log('seg %s -> %s' % (lab, None if not n else (n['box'], n.get('clickable'))))
    # 卡片
    cards = []
    for n in tp.nodes_all(xml3) if hasattr(tp, 'nodes_all') else pi.nodes(xml3):
        d = n.get('content-desc') or ''
        m = re.match(r'\s*(\d{2})\b', d)
        if m:
            cards.append((int(m.group(1)), n['box'], d[:60]))
    tp.log('cards visible=%d nums=%s' % (len(cards), sorted(c[0] for c in cards)))
    for c in sorted(cards):
        tp.log('   card %02d %s desc=%r' % c)
    tp.log('sheet clickables(%d):' % len(tp.all_clickable(xml3)))
    for n in tp.all_clickable(xml3):
        tp.log('   %s %r' % (n['box'], (n.get('content-desc') or n.get('text') or '')[:50]))


main()
