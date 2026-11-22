"""手机收口轮 (2026-10-10) 共用工具 —— OPPO PMA110 / com.pipocket.pipoc v1.2.36(225)。

纪律（AGENTS §5.3 / MEMORY）：
  * 坐标一律来自 uiautomator dump，每次点击前重新 dump；
  * 截图走 `screencap -p` + pull（不用 exec-out 重定向）；
  * 真机图是 Display-P3 ⇒ 比色前转 sRGB；**稿一律直读**（LESSONS L56）；
  * 顺序：先装 v1.2.36 并校验三处哈希，再采证。
"""
import os
import re
import statistics
import subprocess
import time

from PIL import Image

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '3B1647011PA00000'
PKG = 'com.pipocket.pipoc'
ACT = 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity'
ROOT = r'F:\workspace\pi-mobile'
OUT = os.path.join(ROOT, r'_scratch\phone-closeout-2026-10-10')
SHOTS = os.path.join(OUT, 'shots')
REND = os.path.join(ROOT, r'UI-Design-Gemini\renders')


# ---------------------------------------------------------------- 目录/读取（容错）
def _ensure_dir(p):
    try:
        os.makedirs(p, exist_ok=True)
        return True
    except OSError:
        return False


def _read_text(p):
    try:
        with open(p, encoding='utf-8', errors='ignore') as f:
            return f.read()
    except OSError:
        return ''


for _d in (OUT, SHOTS):
    _ensure_dir(_d)

# 手机逻辑尺寸 360x792 dp @4.0 ⇒ 1440x3168 px（竖）/ 3168x1440 px（横）
SCALE = 4.0
PORT = (1440, 3168)
LAND = (3168, 1440)


# ---------------------------------------------------------------- adb 基础
def wait_device(tries=30, gap=5.0):
    """USB 会瞬断（真机实测）——等设备回来再继续，最多 tries×gap 秒。"""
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
    subprocess.run([ADB, '-s', SERIAL, 'pull', remote, local],
                   capture_output=True, timeout=300)
    return local


def tap(x, y, wait=1.2):
    sh('input', 'tap', str(int(x)), str(int(y)))
    time.sleep(wait)


def swipe(x1, y1, x2, y2, ms=320, wait=0.8):
    sh('input', 'swipe', str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(int(ms)))
    time.sleep(wait)


def shot(name, tag=None, subdir=None):
    """截图并落盘；返回 PIL.Image（RGB，未做 P3 转换）。"""
    sh('screencap', '-p', '/sdcard/_ph.png')
    name = name if str(name).lower().endswith('.png') else name + '.png'
    d = SHOTS if tag is None else os.path.join(OUT, tag)
    if subdir:
        d = os.path.join(d, subdir)
    _ensure_dir(d)
    p = os.path.join(d, name)
    pull('/sdcard/_ph.png', p)
    sh('rm', '/sdcard/_ph.png')
    return Image.open(p).convert('RGB')


def focused():
    o = sh('dumpsys', 'window', 'displays')
    m = re.findall(r'mCurrentFocus=(\S+ \S+ [^\s]+)', o)
    return m[-1] if m else ''


def assert_foreground(tag=''):
    """断言前台包名（AGENTS §5.3 ②）。"""
    f = focused()
    ok = PKG in f
    if not ok:
        raise SystemExit(f'FOREGROUND-FAIL[{tag}]: {f}')
    return f


def wake_launch(retries=3):
    for _ in range(retries):
        if PKG in focused():
            return True
        sh('input', 'keyevent', '224')
        sh('wm', 'dismiss-keyguard')
        sh('am', 'start', '-n', ACT)
        time.sleep(3.0)
    return PKG in focused()


def force_stop_launch():
    sh('am', 'force-stop', PKG)
    time.sleep(1.0)
    sh('am', 'start', '-n', ACT)
    time.sleep(4.0)


def shot_size():
    """真实方向只信截图尺寸（`wm size` 不随旋转变化）。"""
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


def font_scale(v='1.0'):
    sh('settings', 'put', 'system', 'font_scale', v)


# ---------------------------------------------------------------- UI dump
def dump(tag='ui'):
    sh('uiautomator', 'dump', '/sdcard/_ph.xml')
    p = os.path.join(SHOTS, tag + '.xml')
    pull('/sdcard/_ph.xml', p)
    sh('rm', '/sdcard/_ph.xml')
    return _read_text(p)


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


def find(xml, *keys, clickable=None, region=None):
    out = []
    for n in nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '') + '\n' + (n.get('hint') or '')
        if all(k in blob for k in keys):
            if region:
                x1, y1, x2, y2 = region
                if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                    continue
            out.append(n)
    return out


def dp(box):
    return tuple(round(v / SCALE, 1) for v in box)


def by_desc_prefix(xml, prefix, clickable=None):
    for n in nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        d = n.get('content-desc') or ''
        if d.startswith(prefix):
            return n
    return None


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
    return '—' if c is None else '#%02X%02X%02X' % tuple(int(v) for v in c[:3])  # noqa: UP031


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


def render(theme_id, view):
    """稿路径：<id>_<view>.png（稿一律直读，禁 P3 转换 —— L56）。"""
    p = os.path.join(REND, f'{theme_id}_{view}.png')
    return p if os.path.exists(p) else None


PHONE_VIEWS = ['phone_portrait_chat', 'phone_portrait_engine', 'phone_portrait_settings',
               'phone_portrait_mcp_hub', 'phone_portrait_mcp_drawer', 'phone_portrait_mcp_oauth',
               'phone_landscape']


def log(msg, fn='REPORT.txt'):
    line = str(msg)
    try:
        with open(os.path.join(OUT, fn), 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except OSError:
        pass
    print(line.encode('ascii', 'replace').decode('ascii'))

# ---------------------------------------------------------------- P3 → sRGB
import numpy as _np  # noqa: E402

_M_SRGB = _np.array([[0.4124564, 0.3575761, 0.1804375],
                     [0.2126729, 0.7151522, 0.0721750],
                     [0.0193339, 0.1191920, 0.9503041]])
_M_P3 = _np.array([[0.4865709, 0.2656677, 0.1982173],
                   [0.2289746, 0.6917385, 0.0792869],
                   [0.0000000, 0.0451134, 1.0439444]])
_M_SRGB_INV = _np.linalg.inv(_M_SRGB)


def _lin(c):
    c = c / 255.0
    return _np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _gam(c):
    c = _np.clip(c, 0, 1)
    return _np.clip(_np.where(c <= 0.0031308, c * 12.92,
                              1.055 * c ** (1 / 2.4) - 0.055), 0, 1) * 255


def to_srgb(img):
    """真机截图（Display-P3）→ sRGB。**只转真机**；稿一律直读（LESSONS L56）。"""
    arr = _np.asarray(img.convert('RGB')).astype(float)
    xyz = (_M_P3 @ _lin(arr).reshape(-1, 3).T).T
    srgb = _np.clip((_M_SRGB_INV @ xyz.T).T, 0, 1)
    return Image.fromarray(_gam(srgb).reshape(arr.shape).round().astype(_np.uint8))
