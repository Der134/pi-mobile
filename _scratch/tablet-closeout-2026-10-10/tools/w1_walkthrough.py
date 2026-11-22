# -*- coding: utf-8 -*-
"""W1：平板竖/横整页走查（主要页面截图 + 非白比），防整页空白（UI 冻结判据 3）。"""
import time

import tp
import pi
import r2_themes as R


def taps(label, region=None, wait=1.6, prefix=False):
    """按 content-desc/text 精确（prefix=前缀）点击；每次先 dump。"""
    xml = pi.dump('w1_find')
    for nd in pi.clickables(xml):
        d = R.norm(nd.get('content-desc')).strip() or R.norm(nd.get('text')).strip()
        hit = d.startswith(label) if prefix else (d == label)
        if hit:
            if region:
                x1, y1, x2, y2 = region
                if not (x1 <= nd['cx'] <= x2 and y1 <= nd['cy'] <= y2):
                    continue
            pi.tap(nd['cx'], nd['cy'], wait)
            return True, nd['box']
    return False, None


def rail(label):
    xml = pi.dump('w1_rail')
    for nd in pi.clickables(xml):
        d = R.norm(nd.get('content-desc')).strip()
        w, h = nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]
        if w < 320 and h < 320 and d.startswith(label):
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def shot(tag):
    img, p = tp.shot(tag)
    nw = pi.nonwhite(img)
    tp.log('%-42s size=%s nonwhite=%s %s' % (tag, img.size, nw, 'OK' if nw > 0.02 else '!! 疑似空白'))
    return img, nw


def settings_nav(label):
    """设置页左导航（平板两级树）：点导航项标签。"""
    ok, box = taps(label, region=(150, 250, 900, 2200), wait=1.5)
    tp.log('  settings nav %r -> %s %s' % (label, ok, box))
    return ok


def walk(orient):
    tp.log('--- %s 走查 ---' % orient)
    tp.log('shot_size=%s' % (pi.rotate(orient),))
    for page in ('引擎', '会话', '聊天', '设置'):
        if not rail(page):
            tp.log('!! rail %r 未定位' % page)
            continue
        shot('w1_%s_%s' % (orient[:4], page))
    # 设置页各分组
    for nav in ('压缩与重试', 'MCP 协议生态', '扩展与技能', '供应商凭证', '外观', '关于'):
        if settings_nav(nav):
            shot('w1_%s_set_%s' % (orient[:4], nav))
    # 资源页（扩展与技能组 → 资源入口）
    settings_nav('扩展与技能')
    for lab in ('资源', '技能'):
        ok, box = taps(lab, region=(900, 250, 3200, 2136), wait=1.8, prefix=True)
        tp.log('  resource entry %r -> %s %s' % (lab, ok, box))
        if ok:
            shot('w1_%s_resources' % orient[:4])
            break
    pi.sh('input', 'keyevent', '4')          # 从资源页返回（子页）


tp.log('=== W1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
walk('landscape')
walk('portrait')
pi.rotate('landscape')
tp.log('done')
