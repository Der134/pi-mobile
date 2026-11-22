# -*- coding: utf-8 -*-
"""PB4（B16 真取证）：开诊断 + 黑洞代理制造**对话级失败** → 正确点「诊断包」→ 拉**新**包 → 统计帧。"""
import io
import os
import re
import subprocess
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pb4.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SERIAL = '02888C1205441540'
DIAG_REMOTE = '/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics'
COMPOSER = (1735, 1970)
PROXY_ROW = (2022, 255)
BLACKHOLE = 'http://127.0.0.1:9'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def restart_engine():
    pi.tap(95, 310, 1.8)
    ok, _ = W.tap_label('停止引擎', region=(1900, 200, 3200, 2136))
    time.sleep(4.0)
    ok2, _ = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
    time.sleep(12.0)
    return ok, ok2


def diag_switch(on):
    pi.tap(95, 772, 1.8)
    W.tap_label('压缩与重试', region=(100, 200, 1400, 2300), maxarea=900 * 220)
    time.sleep(1.0)
    sws = sorted([nd for nd in pi.clickables(pi.dump('pb4_sw'))
                  if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
                  and nd['box'][3] - nd['box'][1] < 220], key=lambda n: n['box'][1])
    if len(sws) < 3:
        return 'no-switch'
    if (sws[2].get('checked') == 'true') != on:
        pi.tap(sws[2]['cx'], sws[2]['cy'], 2.2)
        time.sleep(1.0)
        sws = sorted([nd for nd in pi.clickables(pi.dump('pb4_sw2'))
                      if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
                      and nd['box'][3] - nd['box'][1] < 220], key=lambda n: n['box'][1])
    return sws[2].get('checked') if len(sws) >= 3 else None


def proxy_set(url):
    pi.tap(95, 772, 1.8)
    W.tap_label('网络', region=(100, 200, 1400, 2300), maxarea=900 * 220)
    time.sleep(1.0)
    pi.tap(*PROXY_ROW, 2.0)
    time.sleep(1.0)
    pi.tap(1600, 1100, 0.9)
    pi.sh('input', 'keyevent', '123')
    for _ in range(45):
        pi.sh('input', 'keyevent', '67')
    if url:
        pi.sh('input', 'text', url)
    time.sleep(0.7)
    for nd, b in dn('pb4_dlg'):
        if b in ('确定', '保存') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            break
    time.sleep(1.2)
    return [b[:60] for nd, b in dn('pb4_net') if 'httpProxy' in b][:1]


def remote_names():
    out = pi.sh('ls', '-t', DIAG_REMOTE)
    return [n for n in out.split() if n.endswith('.txt')]


L = []
L.append('=== PB4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
if not require_app():
    sys.exit(1)

before = remote_names()
L.append('起始远端包 = %s' % before[:2])

L.append('① 开诊断帧 -> %r；重启 -> %r' % (diag_switch(True), restart_engine()))
L.append('② 黑洞代理 -> %s；重启 -> %r' % (proxy_set(BLACKHOLE), restart_engine()))
if not require_app():
    sys.exit(1)

pi.tap(95, 616, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', 'reply with exactly B16PROBE')
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
time.sleep(22.0)
L.append('③ 失败卡文本 = %s' % [b[:80] for _, b in dn('pb4_after') if '失败' in b or '超时' in b][:1])
W.shot('pb4_01_fail')

# ④ 精确定位「诊断包」按钮
pi.tap(95, 310, 1.8)
btn = None
for nd, b in dn('pb4_eng'):
    if '诊断包' in b and nd is not None:
        btn = (nd, b)
        break
L.append('④ 诊断包按钮 = %r' % ((None if btn is None else (list(btn[0]['box']), btn[1][:30])),))
if btn is not None:
    pi.tap(btn[0]['cx'], btn[0]['cy'], 2.0)
    time.sleep(9.0)
after = remote_names()
new = [n for n in after if n not in before]
L.append('   新包 = %s' % new[:2])
W.shot('pb4_02_exported')
target = new[0] if new else (after[0] if after else None)
if target:
    local = os.path.join(tp.OUT, 'diag_b16_%s' % target)
    subprocess.run([ADB, '-s', SERIAL, 'pull', '%s/%s' % (DIAG_REMOTE, target), local],
                   capture_output=True, timeout=180)
    txt = io.open(local, encoding='utf-8', errors='ignore').read()
    lines = txt.split('\n')
    diag = [l for l in lines if '[diag' in l]
    fail = [l for l in diag if '"success":false' in l or 'success:false' in l]
    msgend = [l for l in diag if 'message_end' in l]
    promptish = [l for l in fail if 'prompt' in l]
    L.append('   包 = %s；总行 %d；[diag] %d；success:false %d；其中 prompt %d；message_end %d' % (
        target, len(lines), len(diag), len(fail), len(promptish), len(msgend)))
    for l in (promptish + msgend + fail)[:8]:
        L.append('   >> ' + l.strip()[:240])
else:
    L.append('!! 没拿到诊断包')

L.append('⑤ 还原：清代理 -> %s；关诊断 -> %r；重启 -> %r' % (
    proxy_set(''), diag_switch(False), restart_engine()))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
