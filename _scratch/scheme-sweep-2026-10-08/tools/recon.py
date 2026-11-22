# -*- coding: utf-8 -*-
"""侦察：设备状态 / 当前主题 / rail 与设置导航坐标 / 主题选择器几何。

用法：python recon.py [step]
  step=info     仅设备信息
  step=chat     前台 + 横屏 + 聊天页截图 + 点击节点 + 色块网格
  step=settings 设置页 → 左导航 → 外观 → 选择主题 → 选择器几何
不传 = 全部
"""
import json
import os
import re
import sys

import pi
from PIL import Image, ImageDraw

OUT = pi.OUT
STEP = sys.argv[1] if len(sys.argv) > 1 else 'all'
rep = {}


def grid(img, tag):
    """粗色块网格（每 200px 采样）→ 文本表，便于无图定位布局。"""
    px = img.load()
    w, h = img.size
    lines = []
    ys = list(range(100, h, 200))
    xs = list(range(100, w, 200))
    lines.append('      ' + ''.join('%9d' % x for x in xs))
    for y in ys:
        row = []
        for x in xs:
            r, g, b = px[x, y]
            row.append('%02X%02X%02X' % (r, g, b))
        lines.append('%5d ' % y + ' '.join(row))
    txt = '\n'.join(lines)
    open(os.path.join(OUT, 'shots', 'grid_%s.txt' % tag), 'w', encoding='utf-8').write(txt)
    return txt


def show_nodes(xml, tag, region=None, only_click=True):
    ns = pi.clickables(xml, region) if only_click else pi.nodes(xml)
    lines = ['# %s  nodes=%d' % (tag, len(ns))]
    for n in sorted(ns, key=lambda n: (n['box'][1], n['box'][0])):
        lines.append('%-28s desc=%-24s text=%-24s box=%s' % (
            n.get('class', '')[-26:], (n.get('content-desc') or '')[:22],
            (n.get('text') or '')[:22], n['box']))
    txt = '\n'.join(lines)
    open(os.path.join(OUT, 'shots', 'nodes_%s.txt' % tag), 'w', encoding='utf-8').write(txt)
    print(txt)
    return ns


# ------------------------------------------------------------------ info
def step_info():
    rep['wm_size'] = pi.size()
    rep['wm_density'] = pi.sh('wm', 'density').strip()
    rep['focus'] = pi.focused()
    v = pi.sh('dumpsys', 'package', pi.PKG)
    m = re.search(r'versionName=(\S+)', v)
    rep['versionName'] = m.group(1) if m else '?'
    m = re.search(r'versionCode=(\d+)', v)
    rep['versionCode'] = m.group(1) if m else '?'
    rep['rotation'] = pi.sh('settings', 'get', 'system', 'user_rotation').strip()
    rep['screen_off_timeout'] = pi.sh('settings', 'get', 'system', 'screen_off_timeout').strip()
    print(json.dumps(rep, ensure_ascii=False, indent=2))


# ------------------------------------------------------------------ chat
RAIL_X = 200


def step_chat():
    print('awake=', pi.awake_foreground())
    print('size=', pi.rotate('landscape'))
    pi.tap(RAIL_X, 1000, 1.5)                    # 先点 rail 中部占位（稍后按 dump 修正）
    img = pi.shot('recon_landscape.png')
    rep['land_size'] = img.size
    rep['nonwhite'] = pi.nonwhite(img)
    print('grid:\n' + grid(img, 'landscape'))
    xml = pi.dump('recon_land')
    ns = show_nodes(xml, 'recon_land', region=(0, 0, 420, 2136))
    rep['rail_candidates'] = [(n['box'], n.get('content-desc'), n.get('text')) for n in ns]
    img.save(os.path.join(OUT, 'shots', 'recon_landscape.png'))


# ------------------------------------------------------------------ settings/picker
def step_settings():
    pi.awake_foreground()
    pi.rotate('landscape')
    # 1) 进设置页：rail 最下方那个可点节点
    xml = pi.dump('recon_land2')
    ns = pi.clickables(xml, region=(0, 0, 420, 2136))
    if ns:
        target = max(ns, key=lambda n: n['cy'])
        print('rail pick ->', target['box'], target.get('content-desc'))
        pi.tap(target['cx'], target['cy'], 2.0)
    s1 = pi.shot('recon_settings1.png')
    print('settings nonwhite=', pi.nonwhite(s1))
    show_nodes(pi.dump('recon_settings1'), 'recon_settings1', only_click=True)

    # 2) 设置左导航（平板）逐项点：打印每项 bounds
    xml = pi.dump('recon_settings1b')
    ns = pi.clickables(xml)
    nav = [n for n in ns if n['cx'] < 1400 and 300 < n['cy'] < 2100]
    print('nav candidates:', len(nav))
    for i, n in enumerate(nav):
        print(i, n['box'], n.get('content-desc'), n.get('text'))

    # 3) 尝试「外观」：优先取 desc/text 含「外观」，否则取导航列表里的固定序号
    pick = None
    for n in ns:
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if '外观' in blob:
            pick = n
            break
    if pick:
        print('tap 外观 ->', pick['box'])
        pi.tap(pick['cx'], pick['cy'], 1.8)
        s2 = pi.shot('recon_settings2.png')
        show_nodes(pi.dump('recon_settings2'), 'recon_settings2', only_click=True)
        print('after-nav nonwhite=', pi.nonwhite(s2))
        rep['appearance_tapped'] = True
    else:
        rep['appearance_tapped'] = False
        print('!! dump 中未找到「外观」文本节点（Flutter 语义树可能不暴露）')

    # 4) 「选择主题」按钮
    xml = pi.dump('recon_settings2b')
    btn = None
    for n in pi.clickables(xml):
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if '选择主题' in blob or '主题' in blob:
            btn = n
            break
    if btn:
        print('tap 选择主题 ->', btn['box'])
        pi.tap(btn['cx'], btn['cy'], 2.0)
    else:
        print('!! 未找到「选择主题」节点，改为打印全部 clickable 供人工定位')
        show_nodes(xml, 'recon_settings2b_all')
    pk = pi.shot('recon_picker.png')
    print('picker nonwhite=', pi.nonwhite(pk))
    print('grid:\n' + grid(pk, 'picker'))
    show_nodes(pi.dump('recon_picker'), 'recon_picker', only_click=True)
    rep['picker_size'] = pk.size


if STEP in ('all', 'info'):
    step_info()
if STEP in ('all', 'chat'):
    step_chat()
if STEP in ('all', 'settings'):
    step_settings()

open(os.path.join(OUT, 'shots', 'recon.json'), 'w', encoding='utf-8').write(
    json.dumps(rep, ensure_ascii=False, indent=2))
print('\nDONE recon step=%s' % STEP)
