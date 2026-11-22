# -*- coding: utf-8 -*-
"""Pi 1.1.0 平板零成本回归 —— 共用工具（前台安全门 + 证据落盘 + 报告累加）。

纪律（AGENTS.md §5.3）：
  * 只用应用内导航，**绝不** `input keyevent 4`（设置/子页按 BACK 会直接退出 App）；
  * 每个阶段开始断言「前台包名含 com.pipocket.pipoc」+「截图尺寸 = 2136x3200（竖屏）」；
  * 坐标一律现取 uiautomator dump，不用标定硬编码（本脚本只把它当运行时断言）；
  * 零模型调用：不点「发送 / 连通性自检 / 强制重启 / 重装引擎资产 / 主题卡 / 模型行」。
"""
import io
import os
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import th      # noqa: E402  (复用：th.pi 里的 adb/dump/shot/采样；本模块只换 OUT 与安全门)
import pi      # noqa: E402

ROOT = r'F:\workspace\pi-mobile'
REG = os.path.join(ROOT, r'_scratch\pi110-2026-10-11\regression')
OUT = REG
PISHOTS = os.path.join(ROOT, r'_scratch\pi110-2026-10-11\shots')
SHOTS = os.path.join(REG, 'shots')
LOGS = os.path.join(REG, 'logs')
REPORT = os.path.join(REG, 'REPORT.md')
JSON = os.path.join(REG, 'report.json')

for _d in (SHOTS, LOGS):
    os.makedirs(_d, exist_ok=True)
pi.SHOTS = SHOTS
pi.OUT = OUT
th.OUT = OUT

PKG = 'com.pipocket.pipoc'
SERIAL = '02888C1205441540'
WANT_SIZE = (2136, 3200)          # 竖屏；方向只信截图（wm size 不随旋转变化）

LOG = []
VERDICTS = []      # (stage, criterion, verdict, result, evidence)
NOTES = []         # 需 Lead 拍板 / 偏差
STAGE = ['gate']


# ------------------------------------------------------------------ 日志
def log(m):
    """内存日志存**真 UTF-8**；控制台打印走 ascii-replace（Windows 控制台代码页不稳）。"""
    line = '%s | %s' % (STAGE[0], m)
    LOG.append(line)
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode('ascii', 'replace').decode('ascii'))


def note(m):
    NOTES.append(m)
    log('[note] %s' % m)


def verdict(criterion, ok, result, evidence):
    VERDICTS.append((STAGE[0], criterion, 'PASS' if ok else 'FAIL', str(result), str(evidence)))
    return ok


def warn(criterion, result, evidence):
    VERDICTS.append((STAGE[0], criterion, 'WARN', str(result), str(evidence)))
    return False


def stage(name):
    STAGE[0] = name
    log('')
    log('================ 阶段 %s ================' % name)


def save_logs():
    with io.open(os.path.join(LOGS, 'run.log'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(LOG) + '\n')
    with io.open(os.path.join(LOGS, 'verdicts.tsv'), 'w', encoding='utf-8', newline='\n') as fh:
        for row in VERDICTS:
            fh.write('\t'.join(row) + '\n')


# ------------------------------------------------------------------ 设备
def dev(*args, timeout=120):
    return pi.sh(*args, timeout=timeout)


def focused():
    return pi.focused()


def dump(tag):
    """每次读取前先过安全门（禁 BACK 后唯一可靠的“还在 App 内”判据）。"""
    f = focused()
    if PKG not in f:
        raise SystemExit('FOREGROUND-LOST[%s]: %s' % (tag, f))
    return pi.dump(tag)


def shot(name):
    """截图（先过安全门；尺寸必须 = 竖屏 2136x3200，否则冻结）。"""
    f = focused()
    if PKG not in f:
        raise SystemExit('FOREGROUND-LOST[shot %s]: %s' % (name, f))
    img = pi.shot(name)
    if img.size != WANT_SIZE:
        raise SystemExit('SIZE-FAIL[%s]: %s != %s' % (name, img.size, WANT_SIZE))
    return img


def swipe(x1, y1, x2, y2, ms=400, wait=0.9):
    """滚动（先过安全门；页内滚动，不发送任何模型请求）。"""
    f = focused()
    if PKG not in f:
        raise SystemExit('FOREGROUND-LOST[swipe]: %s' % f)
    return pi.swipe(x1, y1, x2, y2, ms, wait)


def nodes(xml):
    return pi.nodes(xml)


def blob(n):
    """content-desc + text；把 uiautomator 的 XML 实体还原成可读文本。"""
    s = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
    return (s.replace('&#10;', '\n').replace('&amp;', '&')
             .replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"'))


def find(xml, *keys, clickable=None, region=None, startswith=None):
    out = []
    for n in nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        d = (n.get('content-desc') or '')
        b = blob(n)
        if startswith is not None and not d.startswith(startswith):
            continue
        if not all(k in b for k in keys):
            continue
        if region:
            x1, y1, x2, y2 = region
            if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                continue
        out.append(n)
    return out


def tap(n, wait=1.6):
    pi.tap(n['cx'], n['cy'], wait)


def tap_xy(x, y, wait=1.2):
    pi.tap(x, y, wait)


def tap_rail(label, wait=2.0):
    """应用内左栏导航（内容 desc 精确等于 rail 标签）。"""
    xml = dump('rail_%s' % label)
    for n in nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            tap(n, wait)
            return True
    return False


def scrims(xml):
    """模态遮罩（模型选择器/主题选择器等 bottom sheet 的 Scrim）。"""
    return [n for n in nodes(xml) if (n.get('content-desc') or '').strip() == 'Scrim']


def dismiss_scrim(xml, tag='dismiss'):
    """点遮罩内空白处关掉 bottom sheet（零写入；不用 BACK）。"""
    sc = scrims(xml)
    if not sc:
        return False
    b = sc[0]['box']
    x = int((b[0] + b[2]) / 2)
    y = b[1] + max(12, int((b[3] - b[1]) * 0.12))
    log('  Scrim box=%s ⇒ 点 (%d,%d) 关闭' % (b, x, y))
    tap_xy(x, y, 1.6)
    d = dump('%s_after' % tag)
    return not scrims(d)


def shot_size():
    """真实方向只能从截图读；探针图落到 regression/_probe/（不污染 shots/）。"""
    tag = '_probe'
    os.makedirs(os.path.join(SHOTS, tag), exist_ok=True)
    pi.sh('screencap', '-p', '/sdcard/_probe.png')
    p = os.path.join(SHOTS, tag, 'probe.png')
    pi.pull('/sdcard/_probe.png', p)
    pi.sh('rm', '/sdcard/_probe.png')
    from PIL import Image
    return Image.open(p).size


# ------------------------------------------------------------------ 断言
def gate(tag):
    """前台安全门 + 截图尺寸断言；不满足即抛 SystemExit（冻结，不得继续跑）。

    顺序刻意如此（AGENTS §5.3 ⑥）：**先判前台**，非目标 App ⇒ 立刻退出、一个字节输入都不发
    （连 screencap 都不做）。
    """
    f = focused()
    log('  [gate:%s] foreground=%s' % (tag, f))
    if PKG not in f:
        raise SystemExit('GATE-FAIL[%s] 前台不是 %s（设备被占用）⇒ 零输入退出' % (tag, PKG))
    sz = shot_size()
    log('  [gate:%s] shot_size=%s' % (tag, sz))
    if tuple(sz) != WANT_SIZE:
        raise SystemExit('GATE-FAIL[%s] 截图尺寸 %s != %s（方向/显示异常）' % (tag, sz, WANT_SIZE))
    return f, sz


def med(img, x, y, r=8):
    return pi.med(img, x, y, r)


def nonwhite(img, box=None):
    return pi.nonwhite(img, box)


# ------------------------------------------------------------------ 主题（只读部分）
def parse_specs():
    return pi.parse_specs()


SPECS = parse_specs()


def spec(n):
    return SPECS[n]


def theme_row(xml):
    """设置页「外观」组里的 `App 主题（当前：<nameZh>）` 行。"""
    for n in nodes(xml):
        b = blob(n)
        if 'App 主题' in b:
            m = re.search(r'当前：([^）)]+)', b)
            return n, (m.group(1).strip() if m else None)
    return None, None
