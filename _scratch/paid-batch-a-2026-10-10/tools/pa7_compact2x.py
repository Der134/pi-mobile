# -*- coding: utf-8 -*-
"""PA6（批次 A 核心）：A3 compact 大会话（~30.6k tokens）真机实测。

步骤：/import 大会话夹具（零成本建 >20k 上下文）→ 模型切 deepseek-flash → 手动「立即压缩上下文」
     → 计时轮询到回执 → 导出诊断包 → 拉回并解析 `[diag …]` 帧（请求→首帧 / 请求→完成 elapsedMs）。
花费：1 次 compact（~30.6k 输入）。"""
import os
import re
import subprocess
import time

import tp
import pi
import w2_walkthrough as W

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '02888C1205441540'
LAND = (3200, 2136)
COMPOSER = (1735, 1970)
DL = '/storage/emulated/0/Download'
OUT = tp.OUT


def ensure_landscape():
    pi.rotate('landscape')
    sz = pi.shot_size()
    if sz != LAND:
        tp.log('!! 方向断言失败：%s' % (sz,))
        return False
    return True


def type_send(text, wait=6.0):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def texts():
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump('pa6'))]


def pick_model(name):
    xml = pi.dump('pa7_chip')
    chip = None
    for nd in pi.clickables(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '·' in b and nd['box'][1] < 330 and 900 < nd['box'][0] < 1500:
            chip = nd
            break
    if chip is None:
        return 'no-chip'
    pi.tap(chip['cx'], chip['cy'], 2.0)
    for i in range(6):
        x2 = pi.dump('pa7_pick%d' % i)
        for nd in pi.clickables(x2):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return 'picked:%s' % b.strip()[:40]
        pi.swipe(1600, 1600, 1600, 700, 260, 0.8)
    return 'not-found'


def context_pct():
    for x in texts():
        m = re.search(r'上下文\s*(\d+%)', x)
        if m:
            return m.group(1)
    return '?'


def export_and_pull_diag(tag):
    """导出诊断包 → 拉回 → 返回文本内容。"""
    ok, box = W.tap_label('诊断包', region=(1900, 200, 3200, 2136))
    tp.log('导出诊断包 -> %s %s' % (ok, box))
    time.sleep(8.0)
    tp.shot('pa7_%s_diagexport' % tag)
    remote = '/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics'
    listing = pi.sh('ls', '-t', remote)
    tp.log('diagnostics listing: %s' % listing.strip().replace('\n', ' | ')[:200])
    names = [n for n in listing.split() if n.endswith('.txt')]
    if not names:
        return None
    newest = names[0]
    local = os.path.join(OUT, 'diag_%s_%s' % (tag, newest))
    subprocess.run([ADB, '-s', SERIAL, 'pull', '%s/%s' % (remote, newest), local],
                   capture_output=True, timeout=180)
    return local


tp.log('=== PA7 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not ensure_landscape():
    raise SystemExit(1)

pi.tap(95, 616, 1.6)                    # rail 聊天
type_send('/import %s/a3big2.jsonl' % DL, wait=8.0)
for x in texts():
    if '已导入' in x or '导入失败' in x:
        tp.log('  import: %s' % x[:130])
tp.log('上下文 = %s' % context_pct())
W.shot('pa7_00_imported')

r = pick_model('deepseek-flash')
tp.log('模型 -> %s' % r)

# 「更多」菜单 → 立即压缩上下文
xml = pi.dump('pa7_menu')
more = None
for nd in pi.clickables(xml):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
    if '更多' in b and nd['box'][1] < 330:
        more = nd
        break
tp.log('更多菜单 -> %s' % (more['box'] if more else None,))
if more:
    pi.tap(more['cx'], more['cy'], 2.0)
ok, box = W.tap_label('立即压缩', region=(600, 200, 3200, 2136))
tp.log('立即压缩上下文 -> %s %s' % (ok, box))
time.sleep(1.5)
ok2, box2 = W.tap_label('压缩', region=(600, 200, 3200, 2136), maxarea=900 * 200)
tp.log('确认「压缩」-> %s %s' % (ok2, box2))

t0 = time.time()
done = None
while time.time() - t0 < 700:
    time.sleep(5.0)
    ts = texts()
    if any(('压缩完成' in x) or ('已压缩' in x) or ('压缩失败' in x) or ('error' in x.lower() and '压缩' in x) for x in ts):
        done = [x for x in ts if '压缩' in x][-1]
        break
    if int(time.time() - t0) % 30 < 6:
        tp.log('  t=%.0fs 上下文=%s' % (time.time() - t0, context_pct()))
elapsed = time.time() - t0
tp.log('回执等待 %d 秒；命中=%r' % (elapsed, done))
W.shot('pa7_01_after_compact')
for x in [t for t in texts() if '压缩' in t or '上下文' in t]:
    tp.log('  ui: %s' % x[:120])

local = export_and_pull_diag('a3x2')
if local and os.path.exists(local):
    txt = open(local, encoding='utf-8', errors='ignore').read()
    tp.log('诊断包=%s（%d B）' % (os.path.basename(local), len(txt)))
    for ln in txt.splitlines():
        if 'diag' in ln or 'compaction' in ln or 'elapsedMs' in ln:
            tp.log('  %s' % ln.strip()[:160])
else:
    tp.log('!! 未取到诊断包')
tp.log('done')
