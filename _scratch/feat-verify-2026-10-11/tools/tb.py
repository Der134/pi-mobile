# -*- coding: utf-8 -*-
"""平板取证轮 (2026-10-11) 共用工具 —— Xiaomi Pad 7S Pro / com.pipocket.pipoc v1.3.1(241)。

纪律（AGENTS §5.3）：
  * 禁用系统返回键；页间切换走应用内导航或 force-stop 重启；
  * 每阶段断言前台包名（mCurrentFocus 含 PKG）+ 截图尺寸；
  * 设置页开关先枚举再拨、写后复读、结束还原并复读；
  * 坐标一律来自 uiautomator dump，每次点击前重新 dump；
  * 截图走 `screencap -p` + pull（不用 exec-out 重定向）。
"""
import os
import re
import statistics
import subprocess
import time

from PIL import Image

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '02888C1205441540'          # 平板 Xiaomi Pad 7S Pro（手机 3B1647011PA00000 不许碰）
PKG = 'com.pipocket.pipoc'
ACT = 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity'
ROOT = r'F:\workspace\pi-mobile'
OUT = os.path.join(ROOT, r'_scratch\feat-verify-2026-10-11')
SHOTS = os.path.join(OUT, 'shots')

# 平板逻辑尺寸 1280×854dp @2.5x ⇒ 横 3200×2136 / 竖 2136×3200
SCALE = 2.5
LAND = (3200, 2136)
PORT = (2136, 3200)

for _d in (OUT, SHOTS):
    os.makedirs(_d, exist_ok=True)


# ---------------------------------------------------------------- adb 基础
def wait_device(tries=20, gap=3.0):
    for _ in range(tries):
        p = subprocess.run([ADB, 'devices'], capture_output=True, timeout=60)
        if SERIAL in p.stdout.decode('utf-8', 'ignore'):
            return True
        time.sleep(gap)
    return False


def sh(*args, timeout=180):
    for _ in range(2):
        p = subprocess.run([ADB, '-s', SERIAL, 'shell', *[str(a) for a in args]],
                           capture_output=True, timeout=timeout)
        out = p.stdout.decode('utf-8', 'ignore')
        err = p.stderr.decode('utf-8', 'ignore')
        if 'not found' in err or 'not found' in out:
            wait_device()
            continue
        return out
    return ''


def pull(remote, local):
    p = subprocess.run([ADB, '-s', SERIAL, 'pull', remote, local],
                       capture_output=True, timeout=300)
    return p.stdout.decode('utf-8', 'ignore') + p.stderr.decode('utf-8', 'ignore')


def tap(x, y, wait=1.2):
    sh('input', 'tap', str(int(x)), str(int(y)))
    time.sleep(wait)


def swipe(x1, y1, x2, y2, ms=320, wait=0.8):
    sh('input', 'swipe', str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(int(ms)))
    time.sleep(wait)


def shot(name, tag=None, subdir=None):
    """截图并落盘到 shots/；返回 PIL.Image（RGB）。"""
    sh('screencap', '-p', '/sdcard/_tb.png')
    name = name if str(name).lower().endswith('.png') else name + '.png'
    d = SHOTS if tag is None else os.path.join(OUT, tag)
    if subdir:
        d = os.path.join(d, subdir)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    pull('/sdcard/_tb.png', p)
    sh('rm', '/sdcard/_tb.png')
    return Image.open(p).convert('RGB')


def focused():
    o = sh('dumpsys', 'window', 'displays')
    m = re.findall(r'mCurrentFocus=(\S+ \S+ [^\s]+)', o)
    return m[-1] if m else ''


def assert_foreground(tag=''):
    f = focused()
    if PKG not in f:
        raise SystemExit('FOREGROUND-FAIL[%s]: %s' % (tag, f))
    return f


def safety_gate():
    """共享设备安全门（AGENTS §5.3 ⑥）：仅判断，不做输入。"""
    f = focused()
    return PKG in f, f


def wake_launch(retries=3, allow_launch=True):
    """前台不是目标包时，可选唤醒/拉起（本任务已获授权动平板）。"""
    for _ in range(retries):
        if PKG in focused():
            return True
        if not allow_launch:
            return False
        sh('input', 'keyevent', '224')       # WAKEUP
        sh('wm', 'dismiss-keyguard')
        sh('monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
        time.sleep(3.0)
    return PKG in focused()


def force_stop_launch():
    sh('am', 'force-stop', PKG)
    time.sleep(1.0)
    sh('am', 'start', '-n', ACT)
    time.sleep(4.5)


def shot_size():
    sh('screencap', '-p', '/sdcard/_probe.png')
    p = os.path.join(SHOTS, '_probe.png')
    pull('/sdcard/_probe.png', p)
    sh('rm', '/sdcard/_probe.png')
    return Image.open(p).size


def rotate(orientation, wait=2.0):
    sh('settings', 'put', 'system', 'accelerometer_rotation', '0')
    sh('settings', 'put', 'system', 'user_rotation', '0' if orientation == 'portrait' else '1')
    time.sleep(wait)
    return shot_size()


def free_rotation():
    sh('settings', 'put', 'system', 'accelerometer_rotation', '1')


def keep_awake(on=True):
    sh('settings', 'put', 'system', 'screen_off_timeout', '1800000' if on else '300000')


# ---------------------------------------------------------------- UI dump
def dump(tag='ui'):
    sh('uiautomator', 'dump', '/sdcard/_tb.xml')
    p = os.path.join(SHOTS, tag + '.xml')
    pull('/sdcard/_tb.xml', p)
    sh('rm', '/sdcard/_tb.xml')
    try:
        with open(p, encoding='utf-8', errors='ignore') as f:
            return f.read()
    except OSError:
        return ''


def _unesc(s):
    return (s.replace('&#10;', '\n').replace('&amp;', '&').replace('&lt;', '<')
            .replace('&gt;', '>').replace('&quot;', '"').replace('&apos;', "'"))


def nodes(xml):
    out = []
    for m in re.finditer(r'<node\b([^>]*?)/?>', xml):
        a = m.group(1)
        d = dict(re.findall(r'([\w:.-]+)="([^"]*)"', a))
        d['content-desc'] = _unesc(d.get('content-desc') or '')
        d['text'] = _unesc(d.get('text') or '')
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


def blob(n):
    return '\n'.join([n.get('content-desc') or '', n.get('text') or '', n.get('hint') or '',
                      n.get('resource-id') or ''])


def find(xml, *keys, clickable=None, region=None):
    out = []
    for n in nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        b = blob(n)
        if all(k in b for k in keys):
            if region:
                x1, y1, x2, y2 = region
                if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                    continue
            out.append(n)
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


def switches(xml):
    """枚举所有开关（class 含 Switch 或 checkable=true），按 y 排序。"""
    out = [n for n in nodes(xml)
           if 'Switch' in (n.get('class') or '') or n.get('checkable') == 'true']
    return sorted(out, key=lambda n: n['cy'])


# ---------------------------------------------------------------- 采样
def med(img, cx, cy, r=6):
    px = img.load()
    w, h = img.size
    v = [px[x, y] for x in range(max(0, int(cx - r)), min(w, int(cx + r + 1)))
         for y in range(max(0, int(cy - r)), min(h, int(cy + r + 1)))]
    if not v:
        return (0, 0, 0)
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


def nonwhite(img, box=None):
    im = img.crop(box) if box else img
    px = im.load()
    w, h = im.size
    n = 0
    tot = 0
    step = 4
    for x in range(0, w, step):
        for y in range(0, h, step):
            r, g, b = px[x, y][:3]
            tot += 1
            if r < 244 or g < 244 or b < 244:
                n += 1
    return round(n / float(tot or 1), 4)


# ---------------------------------------------------------------- 日志
LOG = os.path.join(OUT, 'run.log')


def log(msg, fn=None):
    line = str(msg)
    p = os.path.join(OUT, fn) if fn else LOG
    try:
        with open(p, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except OSError:
        pass
    print(line.encode('ascii', 'replace').decode('ascii'))
