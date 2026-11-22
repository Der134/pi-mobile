# -*- coding: utf-8 -*-
"""PB3（v1.2.21 验证）：B16 —— 对话级失败的诊断帧取证（零计费：httpProxy 黑洞）。

步骤：开 compact 诊断帧 → 重启引擎 → httpProxy=黑洞 → 重启引擎 → 发一条提示词（本地失败）
     → 导出诊断包 → 拉回 → 统计 [diag] 帧（失败帧 + 日志量）→ 还原（清代理 + 关诊断 + 重启）。
"""
import io
import os
import subprocess
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pb3.txt'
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


def require_app(what=''):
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
    pi.tap(95, 772, 1.8)                                   # rail 设置
    W.tap_label('压缩与重试', region=(100, 200, 1400, 2300), maxarea=900 * 220)
    time.sleep(1.0)
    sws = sorted([nd for nd in pi.clickables(pi.dump('pb3_sw'))
                  if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
                  and nd['box'][3] - nd['box'][1] < 220], key=lambda n: n['box'][1])
    if len(sws) >= 3:
        cur = sws[2].get('checked') == 'true'
        if cur != on:
            pi.tap(sws[2]['cx'], sws[2]['cy'], 2.2)
            sws2 = sorted([nd for nd in pi.clickables(pi.dump('pb3_sw2'))
                           if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
                           and nd['box'][3] - nd['box'][1] < 220], key=lambda n: n['box'][1])
            return sws2[2].get('checked') if len(sws2) >= 3 else None
        return 'already'
    return 'no-switch'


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
    ok = False
    for nd, b in dn('pb3_dlg'):
        if b in ('确定', '保存') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            ok = True
            break
    time.sleep(1.2)
    back = [b[:60] for nd, b in dn('pb3_net') if 'httpProxy' in b][:1]
    return ok, back


L = []
L.append('=== PB3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
if not require_app():
    sys.exit(1)

L.append('① 开诊断帧 -> %r' % (diag_switch(True),))
L.append('   重启引擎 -> %r' % (restart_engine(),))
L.append('② 设黑洞代理 -> %r' % (proxy_set(BLACKHOLE),))
L.append('   重启引擎 -> %r' % (restart_engine(),))
if not require_app('send'):
    sys.exit(1)

# ③ 发提示词（本地失败，零计费）
pi.tap(95, 616, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', 'reply with exactly B16PROBE')
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
time.sleep(22.0)
W.shot('pb3_01_fail')
L.append('③ 失败后文本：%s' % [b[:90] for _, b in dn('pb3_after') if '失败' in b or '超时' in b][:2])

# ④ 导出诊断包并拉回
pi.tap(95, 310, 1.8)
ok, box = W.tap_label('诊断包', region=(1900, 200, 3200, 2136))
L.append('④ 导出诊断包 -> %s %s' % (ok, box))
time.sleep(8.0)
listing = pi.sh('ls', '-t', DIAG_REMOTE)
names = [n for n in listing.split() if n.endswith('.txt')]
L.append('   远端诊断包 = %s' % names[:2])
local = os.path.join(tp.OUT, 'diag_b16_%s' % (names[0] if names else 'none.txt'))
if names:
    subprocess.run([ADB, '-s', SERIAL, 'pull', '%s/%s' % (DIAG_REMOTE, names[0]), local],
                   capture_output=True, timeout=180)
    txt = io.open(local, encoding='utf-8', errors='ignore').read()
    lines = txt.split('\n')
    diag = [l for l in lines if '[diag' in l]
    fails = [l for l in diag if 'success":false' in l or 'success:false' in l]
    msgend = [l for l in diag if 'message_end' in l]
    L.append('   诊断包行数 = %d；[diag] 行 = %d；成功位 false 行 = %d；message_end 行 = %d' % (
        len(lines), len(diag), len(fails), len(msgend)))
    for l in (fails + msgend)[:6]:
        L.append('   >> ' + l.strip()[:220])
    others = [l for l in diag if l not in fails and l not in msgend]
    L.append('   其他 diag 行（前 3）：%s' % [l.strip()[:120] for l in others[:3]])

# ⑤ 还原
L.append('⑤ 清黑洞代理 -> %r' % (proxy_set(''),))
L.append('   关诊断帧 -> %r' % (diag_switch(False),))
L.append('   重启引擎 -> %r' % (restart_engine(),))
L.append('   前台 = %s' % pi.focused())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
