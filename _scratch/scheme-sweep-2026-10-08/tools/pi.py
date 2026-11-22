# -*- coding: utf-8 -*-
"""PiPocket 平板逐套主题扫描 —— adb 封装 + 令牌解析 + 截图/采样工具。

纪律（AGENTS.md §5.3 / MEMORY §6）：
  * 坐标一律来自 uiautomator dump，每次点击前重新 dump；
  * 判「渲染成不成立」用截图（screencap -p + pull，绝不走 exec-out 重定向）；
  * 主题切换后用 **canvas 采样** 反查真实生效主题（不靠肉眼、不靠 dump 文本）。
"""
import io
import os
import re
import statistics
import subprocess
import time

from PIL import Image

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '02888C1205441540'          # 平板 Xiaomi Pad 7S Pro
PKG = 'com.pipocket.pipoc'
ROOT = r'F:\workspace\pi-mobile'
OUT = os.path.join(ROOT, r'_scratch\scheme-sweep-2026-10-08')
REND = os.path.join(ROOT, r'UI-Design-Gemini\renders')
SPEC = os.path.join(ROOT, r'pipocket\app\lib\ui\theme_specs.dart')
SHOTS = os.path.join(OUT, 'shots')
for _d in (OUT, SHOTS):
    os.makedirs(_d, exist_ok=True)

# 平板逻辑尺寸 1280×854dp @2.5x ⇒ 横屏 3200×2136px / 竖屏 2136×3200px
SCALE = 2.5
LAND = (3200, 2136)
PORT = (2136, 3200)


# ---------------------------------------------------------------- adb 基础
def sh(*args, timeout=120):
    p = subprocess.run([ADB, '-s', SERIAL, 'shell', *[str(a) for a in args]],
                       capture_output=True, timeout=timeout)
    return p.stdout.decode('utf-8', 'ignore')


def pull(remote, local):
    subprocess.run([ADB, '-s', SERIAL, 'pull', remote, local],
                   capture_output=True, timeout=180)
    return local


def tap(x, y, wait=1.2):
    sh('input', 'tap', str(int(x)), str(int(y)))
    time.sleep(wait)


def swipe(x1, y1, x2, y2, ms=320, wait=0.7):
    sh('input', 'swipe', str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(int(ms)))
    time.sleep(wait)


def shot(name, tag=None):
    """截图并落盘到 shots/；返回 PIL.Image（RGB）。"""
    sh('screencap', '-p', '/sdcard/_sweep.png')
    name = name if name.lower().endswith('.png') else name + '.png'
    p = os.path.join(SHOTS, name) if tag is None else os.path.join(OUT, tag, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    pull('/sdcard/_sweep.png', p)
    sh('rm', '/sdcard/_sweep.png')
    return Image.open(p).convert('RGB')


def size():
    return tuple(int(v) for v in re.search(r'(\d+)x(\d+)', sh('wm', 'size')).groups())


# ---------------------------------------------------------------- 设备状态
def focused():
    """返回 mCurrentFocus 整行（含包名/Activity），取不到返回 ''。"""
    o = sh('dumpsys', 'window', 'displays')
    m = re.findall(r'mCurrentFocus=(\S+ \S+ [^\s]+)', o)
    return m[-1] if m else ''


def awake_foreground(retries=3):
    """唤醒 + 拉回前台（锁屏/竞态会截到全黑图，见 MEMORY §6）。"""
    for i in range(retries):
        if PKG in focused():
            return True
        sh('input', 'keyevent', '224')       # WAKEUP
        sh('wm', 'dismiss-keyguard')
        sh('monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
        time.sleep(3.0)
    return PKG in focused()


def shot_size():
    """真实屏幕方向只能从截图尺寸读：`wm size` 报的是**自然尺寸**，不随旋转变化。"""
    sh('screencap', '-p', '/sdcard/_probe.png')
    p = os.path.join(SHOTS, '_probe.png')
    pull('/sdcard/_probe.png', p)
    sh('rm', '/sdcard/_probe.png')
    return Image.open(p).size


def rotate(orientation):
    """orientation: 'portrait' | 'landscape'。返回**截图**尺寸（不是 wm size）。"""
    sh('settings', 'put', 'system', 'accelerometer_rotation', '0')
    sh('settings', 'put', 'system', 'user_rotation', '0' if orientation == 'portrait' else '1')
    time.sleep(2.0)
    return shot_size()


def restore_rotation():
    sh('settings', 'put', 'system', 'accelerometer_rotation', '1')


def keep_awake(on=True):
    sh('settings', 'put', 'system', 'screen_off_timeout', '1800000' if on else '300000')


# ---------------------------------------------------------------- UI dump
def dump(tag='ui'):
    sh('uiautomator', 'dump', '/sdcard/_ui.xml')
    p = os.path.join(SHOTS, tag + '.xml')
    pull('/sdcard/_ui.xml', p)
    sh('rm', '/sdcard/_ui.xml')
    return io.open(p, encoding='utf-8', errors='ignore').read()


def nodes(xml):
    """解析 uiautomator XML → [dict(class,desc,text,clickable,bounds=(x1,y1,x2,y2))]。"""
    out = []
    for m in re.finditer(r'<node\b([^>]*?)/?>', xml):
        a = m.group(1)
        d = dict(re.findall(r'([\w:.-]+)="([^"]*)"', a))
        b = d.get('bounds')
        if not b:
            continue
        bb = re.search(r'\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]', b)
        if not bb:
            continue
        d['box'] = tuple(int(v) for v in bb.groups())
        d['cx'] = (d['box'][0] + d['box'][2]) // 2
        d['cy'] = (d['box'][1] + d['box'][3]) // 2
        out.append(d)
    return out


def clickables(xml, region=None):
    out = []
    for n in nodes(xml):
        if n.get('clickable') != 'true':
            continue
        if region:
            x1, y1, x2, y2 = region
            if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                continue
        out.append(n)
    return out


# ---------------------------------------------------------------- 采样/比对
def med(img, cx, cy, r=6):
    px = img.load()
    w, h = img.size
    v = [px[x, y]
         for x in range(max(0, int(cx - r)), min(w, int(cx + r + 1)))
         for y in range(max(0, int(cy - r)), min(h, int(cy + r + 1)))]
    if not v:
        return (0, 0, 0)
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


def dmax(a, b):
    if a is None or b is None:
        return -1
    return max(abs(a[i] - b[i]) for i in range(3))


def hexs(c):
    return '—' if c is None else '#%02X%02X%02X' % c


def nonwhite(img, box=None):
    """非白像素比（LESSONS L25 固化的整页健康度判据）。"""
    im = img.crop(box) if box else img
    px = im.load()
    w, h = im.size
    n = 0
    step = 3
    tot = 0
    for x in range(0, w, step):
        for y in range(0, h, step):
            r, g, b = px[x, y]
            tot += 1
            if r < 244 or g < 244 or b < 244:
                n += 1
    return round(n / float(tot), 4)


# ---------------------------------------------------------------- 规格解析
def parse_specs():
    """从 theme_specs.dart 解析 22 套令牌 → {num: {...}}（纯文本解析，不 import Dart）。"""
    s = io.open(SPEC, encoding='utf-8').read()
    out = {}
    for b in re.split(r'\n\s*PiThemeSpec\(', s)[1:]:
        mi = re.search(r"id:\s*'([a-z0-9]+)'", b)
        mn = re.search(r'num:\s*(\d+)', b)
        if not (mi and mn):
            continue
        d = {'id': mi.group(1), 'num': int(mn.group(1))}
        for k in ('canvas', 'pane', 'paneAlt', 'card', 'cardAlt', 'input', 'soft',
                  'text', 'text2', 'text3', 'accent', 'accentStrong', 'accentSoft',
                  'ok', 'warn', 'error', 'border', 'borderStrong'):
            m = (re.search(r'\b%s:\s*(?:const\s+)?Color\(0x([0-9A-Fa-f]{8})\)' % k, b)
                 or re.search(r'\b%s:\s*0x([0-9A-Fa-f]{8})' % k, b))
            h = m.group(1) if m else None
            d[k] = None if not h else tuple(int(h[i:i + 2], 16) for i in (2, 4, 6))
        for k, dv in (('radiusCard', 12.0), ('radiusBtn', 10.0), ('borderWidth', 1.0),
                      ('borderWidthStrong', 1.0), ('titleScale', 1.0), ('radiusChip', 999.0)):
            m = re.search(r'\b%s:\s*([0-9.]+)' % k, b)
            d[k] = float(m.group(1)) if m else dv
        m = re.search(r"nameZh:\s*'([^']+)'", b)
        d['nameZh'] = m.group(1) if m else '?'
        m = re.search(r"nameEn:\s*'([^']+)'", b)
        d['nameEn'] = m.group(1) if m else '?'
        m = re.search(r'\bdark:\s*(true|false)', b)
        d['dark'] = bool(m and m.group(1) == 'true')
        m = re.search(r"fontLabel:\s*'([^']*)'", b)
        d['fontLabel'] = m.group(1) if m else ''
        m = re.search(r'\bradiusCard:\s*([0-9.]+)', b)
        d['radiusCard'] = float(m.group(1)) if m else 12.0
        out[d['num']] = d
    return out


SPECS = parse_specs()
SWEEP = [n for n in range(5, 23)]        # 用户指定：05 起 → 22


def spec(n):
    return SPECS[n]


def outdir(n):
    s = spec(n)
    p = os.path.join(OUT, '%02d-%s' % (n, s['id']))
    os.makedirs(p, exist_ok=True)
    return p


def render(name):
    p = os.path.join(REND, name)
    return Image.open(p).convert('RGB') if os.path.exists(p) else None
