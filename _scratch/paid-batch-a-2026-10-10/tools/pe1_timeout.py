# -*- coding: utf-8 -*-
"""PE1（批次 B 尾项）：**确定性超时样本** —— httpProxy 指向黑洞端口 + 超时调到最小 ⇒ 本地空闲超时（provider 收不到请求，零计费）。

纪律（LESSONS L47）：每步断言前台是 pipocket；定位失败硬失败；结束还原 httpProxy 与超时并重启引擎。
"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
COMPOSER = (1735, 1970)
TIMEOUT_CHIP = (2963, 373)      # 「5 分钟（默认）」值芯片
PROXY_ROW = (2022, 255)         # HTTP 代理 行
BLACKHOLE = 'http://127.0.0.1:9'


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def flat(tag):
    try:
        return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def taps(tag='pe1'):
    try:
        return [nd for nd in pi.clickables(pi.dump(tag))]
    except Exception:
        return []


def restart_engine():
    pi.tap(95, 310, 1.8)
    ok, _ = W.tap_label('停止引擎', region=(1900, 200, 3200, 2136))
    time.sleep(4.0)
    ok2, _ = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
    time.sleep(10.0)
    return ok, ok2


def network_page():
    pi.tap(95, 772, 1.8)                                  # rail 设置
    W.tap_label('网络', region=(100, 200, 1400, 2300), maxarea=900 * 220)
    time.sleep(1.0)


tp.log('=== PE1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    tp.log('!! 前台不是 pipocket，终止')
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

network_page()
tp.log('网络页文本: %s' % [x for x in flat('pe1_net') if 'httpProxy' in x or '分钟' in x][:3])

# ① 超时 → 选最小选项
pi.tap(*TIMEOUT_CHIP, 1.6)
opts = []
for nd in taps('pe1_opts'):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    opts.append((nd, b))
tp.log('超时选项：%s' % [b[:20] for _, b in opts][:12])
chosen = None
for nd, b in opts:
    if any(k in b for k in ('1 秒', '2 秒', '3 秒', '5 秒', '10 秒', '15 秒', '30 秒')):
        chosen = (nd, b)
        break
if chosen is None and opts:
    chosen = opts[0]
if chosen:
    pi.tap(chosen[0]['cx'], chosen[0]['cy'], 1.6)
    tp.log('已选超时 = %r' % chosen[1][:24])
else:
    tp.log('!! 没拿到超时选项（硬失败）')
    sys.exit(1)
W.shot('pe1_01_timeout')

# ② httpProxy → 黑洞端口
pi.tap(*PROXY_ROW, 2.0)
W.shot('pe1_02_proxy_dialog')
dlg = [x for x in flat('pe1_dlg') if x][:8]
tp.log('代理对话框文本：%s' % [d[:40] for d in dlg[:4]])
pi.tap(1600, 1100, 1.0)                                   # 点对话框中部（输入框）
pi.sh('input', 'text', BLACKHOLE.replace(':', '%3A') if False else BLACKHOLE)
time.sleep(0.8)
ok, box = W.tap_label('确定', region=(900, 200, 3200, 2136))
if not ok:
    ok, box = W.tap_label('保存', region=(900, 200, 3200, 2136))
tp.log('代理确定 -> %s %s' % (ok, box))
time.sleep(1.5)
tp.log('网络页回读：%s' % [x for x in flat('pe1_net2') if 'httpProxy' in x or '127.0.0.1' in x][:3])
W.shot('pe1_03_proxy_set')

# ③ 重启引擎 + 发送（本地黑洞 ⇒ 应触发空闲超时）
tp.log('重启引擎 -> %r' % (restart_engine(),))
if not require_app():
    tp.log('!! 重启后前台不是 pipocket')
pi.tap(95, 616, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', 'reply with exactly TIMEOUTPROBE')
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
tp.log('已发送，等待 25s')
time.sleep(25.0)
W.shot('pe1_04_timeout_result')
ts = flat('pe1_after')
tp.log('超时后相关文本：')
for x in ts:
    if any(k in x for k in ('超时', '网络', '失败', '错误', 'timeout', 'Timeout', '连接')):
        tp.log('   %s' % x[:150])

# ④ 还原：清空 httpProxy + 超时回默认 + 重启
network_page()
pi.tap(*PROXY_ROW, 2.0)
pi.tap(1600, 1100, 1.0)
pi.sh('input', 'keyevent', '123')      # 光标到末尾
for _ in range(40):
    pi.sh('input', 'keyevent', '67')   # DEL
time.sleep(0.6)
okc, _ = W.tap_label('确定', region=(900, 200, 3200, 2136))
if not okc:
    W.tap_label('保存', region=(900, 200, 3200, 2136))
time.sleep(1.2)
pi.tap(*TIMEOUT_CHIP, 1.6)
for nd in taps('pe1_opts2'):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    if '默认' in b or '5 分钟' in b:
        pi.tap(nd['cx'], nd['cy'], 1.5)
        tp.log('超时还原 = %r' % b[:20])
        break
tp.log('还原后网络页：%s' % [x for x in flat('pe1_net3') if 'httpProxy' in x or '分钟' in x][:3])
tp.log('重启引擎（还原）-> %r' % (restart_engine(),))
tp.log('done')
