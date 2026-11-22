# -*- coding: utf-8 -*-
"""平板收尾轮共用工具：复用 scheme-sweep 的 pi 封装 + 本轮的截图/采样目录。

纪律：坐标一律来自 uiautomator dump，每次点击前重新 dump（AGENTS §5.3）。
"""
import io
import os
import sys
import re
import time

SWEEP_TOOLS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools'
sys.path.insert(0, SWEEP_TOOLS)
import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\tablet-closeout-2026-10-10'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)

REPORT = os.path.join(OUT, 'REPORT.txt')


def log(msg):
    line = str(msg)
    with io.open(REPORT, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    """本轮截图落盘到本目录 shots/。"""
    pi.sh('screencap', '-p', '/sdcard/_tc.png')
    p = os.path.join(SHOTS, name if name.lower().endswith('.png') else name + '.png')
    pi.pull('/sdcard/_tc.png', p)
    pi.sh('rm', '/sdcard/_tc.png')
    from PIL import Image
    return Image.open(p).convert('RGB'), p


def dump(tag='tc'):
    """dump 到本目录 shots/ 下并返回 XML 文本。"""
    pi.sh('uiautomator', 'dump', '/sdcard/_tc.xml')
    p = os.path.join(SHOTS, tag + '.xml')
    pi.pull('/sdcard/_tc.xml', p)
    pi.sh('rm', '/sdcard/_tc.xml')
    return io.open(p, encoding='utf-8', errors='ignore').read()


def find(xml, *keys, clickable=None, region=None):
    """keys 全部命中（content-desc + text）。clickable=None 表示不过滤。"""
    out = []
    for n in pi.nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if all(k in blob for k in keys):
            if region:
                x1, y1, x2, y2 = region
                if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                    continue
            out.append(n)
    return out


def brightness_opt(xml, label):
    """分区控件选项：优先 clickable 节点，退回任意节点（选中态可能不可点）。"""
    hits = find(xml, label, clickable=True)
    if hits:
        return hits[0]
    hits = find(xml, label)
    return hits[0] if hits else None


def all_clickable(xml, min_h=1):
    out = [n for n in pi.clickables(xml) if (n['box'][3] - n['box'][1]) >= min_h]
    return sorted(out, key=lambda n: (n['box'][1], n['box'][0]))
