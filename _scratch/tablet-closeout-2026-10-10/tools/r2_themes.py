# -*- coding: utf-8 -*-
"""R2：主题选择器标定 + 19/20/22(暗)/21(亮) 4pane 抓图。

纪律：每次点击前重新 dump；卡片按 content-desc 的两位编号定位；官方双变体按「重开选择器 → 分段控件」切档。
"""
import os
import re
import sys
import time

import tp
import pi

OUT = tp.OUT
LAND = (3200, 2136)

SEG = {'浅色': None, '深色': None, '跟随系统': None}


def norm(s):
    return (s or '').replace('&#10;', ' ').replace('&amp;', '&')


def card_nodes(xml):
    out = []
    for n in pi.nodes(xml):
        d = norm(n.get('content-desc'))
        m = re.match(r'\s*(\d{2})\b', d)
        if m and n.get('clickable') == 'true':
            n['num'] = int(m.group(1))
            n['desc'] = d
            out.append(n)
    return sorted(out, key=lambda n: n['num'])


def open_picker():
    pi.awake_foreground()
    pi.tap(95, 772, 1.8)                    # rail 设置
    xml = pi.dump('r2_settings')
    nav = tp.find(xml, '外观', region=(0, 300, 900, 2136))
    if not nav:
        tp.log('!! 未找到「外观」导航')
        return None
    pi.tap(nav[0]['cx'], nav[0]['cy'], 1.5)
    xml2 = pi.dump('r2_appearance')
    btn = tp.find(xml2, '选择主题')
    if not btn:
        tp.log('!! 未找到「选择主题」')
        return None
    pi.tap(btn[0]['cx'], btn[0]['cy'], 2.0)
    return pi.dump('r2_sheet')


def calibrate():
    """完整标定：每次重开选择器（回到顶部），逐屏记录卡片坐标与分段控件坐标。"""
    tp.log('--- 标定开始 ---')
    xml = open_picker()
    if xml is None:
        return {}
    for lab in SEG:
        n = tp.brightness_opt(xml, lab)
        SEG[lab] = None if not n else n['box']
        tp.log('SEG %s box=%s clickable=%s' % (lab, None if not n else n['box'],
                                               None if not n else n.get('clickable')))
    table = {}
    step = 0
    while xml is not None:
        cards = card_nodes(xml)
        for c in cards:
            table.setdefault(c['num'], (c['box'], c['cx'], c['cy'], step, c['desc']))
        tp.log('屏%d cards=%s' % (step, sorted(c['num'] for c in cards)))
        if len(cards) == 0 or 22 in table:
            break
        pi.swipe(1600, 1900, 1600, 700, 260, 0.9)
        step += 1
        xml = pi.dump('r2_scroll%d' % step)
        if step > 6:
            break
    tp.log('--- 标定表（共 %d 套） ---' % len(table))
    for num in sorted(table):
        box, cx, cy, st, desc = table[num]
        tp.log('  %02d  box=%s  center=(%d,%d)  第%d屏  desc=%r' % (num, box, cx, cy, st, desc[:50]))
    return table


def select(n, dark=None, table=None):
    """重开选择器 → 滚到目标卡 → 点卡 →（官方）点亮度档 → 关闭。返回 (ok, 说明)。"""
    xml = open_picker()
    if xml is None:
        return False, 'open_picker 失败'
    tgt = None
    for step in range(7):
        cards = card_nodes(xml)
        hit = [c for c in cards if c['num'] == n]
        if hit:
            tgt = hit[0]
            break
        if not cards:
            return False, '无卡片节点'
        pi.swipe(1600, 1900, 1600, 700, 260, 0.9)
        xml = pi.dump('r2_sel_scroll%d' % step)
    if tgt is None:
        return False, '滚动 7 屏仍不可见'
    pi.tap(tgt['cx'], tgt['cy'], 1.8)
    tp.log('select %02d: tap card box=%s desc=%r' % (n, tgt['box'], tgt['desc'][:40]))
    xml2 = pi.dump('r2_after_card')
    # 官方双变体：点亮度档（每次重新 dump 定位）
    if dark is not None:
        lab = '深色' if dark else '浅色'
        opt = tp.brightness_opt(xml2, lab)
        if opt is None:
            return False, '未定位到亮度档 %s' % lab
        pi.tap(opt['cx'], opt['cy'], 1.6)
        tp.log('select %02d: tap %s box=%s' % (n, lab, opt['box']))
    # 关闭
    xml3 = pi.dump('r2_close')
    cl = tp.find(xml3, '关闭')
    if cl:
        pi.tap(cl[0]['cx'], cl[0]['cy'], 1.4)
    else:
        pi.sh('input', 'keyevent', '4')
        time.sleep(1.0)
    return True, 'ok'


def rail(label, wait=2.0):
    xml = pi.dump('r2_rail')
    for nd in pi.clickables(xml):
        d = norm(nd.get('content-desc')).strip()
        w, h = nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(nd['cx'], nd['cy'], wait)
            return True
    return False


def main():
    tp.log('=== R2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    tp.log('shot_size=%s' % (pi.shot_size(),))
    table = calibrate()

    jobs = [(19, None), (20, None), (22, True), (21, False)]
    for n, dark in jobs:
        ok, why = select(n, dark)
        tp.log('select %02d dark=%s -> %s (%s)' % (n, dark, ok, why))
        if not ok:
            continue
        rail('聊天')
        img, p = tp.shot('t%02d_%s_4pane' % (n, 'dark' if dark else ('light' if dark is False else 'fixed')))
        tp.log('  shot=%s size=%s nonwhite=%s' % (p, img.size, pi.nonwhite(img)))
        # 反查当前主题名
        pi.tap(95, 772, 1.6)
        xml = pi.dump('r2_verify%02d' % n)
        for node in pi.nodes(xml):
            d = norm(node.get('content-desc')) + norm(node.get('text'))
            if 'App 主题' in d:
                tp.log('  verify: %s' % d.strip()[:60])
        pi.sh('input', 'keyevent', '4')
        time.sleep(1.2)
        rail('聊天')


if __name__ == '__main__':
    main()
