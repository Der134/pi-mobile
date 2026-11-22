# -*- coding: utf-8 -*-
"""PB7（批次 B 尾项）：真实**空闲超时**样本 —— 把 httpIdleTimeoutMs 调到最小 → 重启引擎 → 发送 → 看错误卡归因 → 还原。

花费：1 次真实调用（可能超时未产出；≈$0.001）。
"""
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
COMPOSER = (1735, 1970)


def flat(tag):
    try:
        return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('  (dump %s 失败：%s)' % (tag, e))
        return []


def restart_engine():
    pi.tap(95, 310, 1.8)
    ok, _ = W.tap_label('停止引擎', region=(1900, 200, 3200, 2136))
    time.sleep(4.0)
    ok2, _ = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
    time.sleep(10.0)
    return ok, ok2


tp.log('=== PB7 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# ① 网络 → HTTP 空闲超时 → 选最小
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('网络', region=(100, 200, 1200, 2300), maxarea=900 * 220)
ok, box = W.tap_label('HTTP 空闲超时', region=(700, 200, 3200, 2300))
tp.log('打开超时选择器 -> %s %s' % (ok, box))
time.sleep(1.5)
opts = []
for nd in pi.clickables(pi.dump('pb7_opts')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    if b:
        opts.append((nd, b))
for nd, b in opts:
    tp.log('  选项: %r @%s' % (b[:40], nd['box']))
chosen = None
for nd, b in opts:
    if any(k in b for k in ('1 秒', '1秒', '2 秒', '3 秒', '5 秒', '10 秒', '30 秒')):
        chosen = (nd, b)
        break
if chosen:
    pi.tap(chosen[0]['cx'], chosen[0]['cy'], 1.5)
    tp.log('已选超时: %r' % chosen[1][:40])
else:
    tp.log('!! 未找到秒级选项（记录为缺口）')
    pi.sh('input', 'keyevent', '4')
W.shot('pb7_00_timeout_set')

# ② 重启引擎 + 发送
tp.log('重启引擎 -> %r' % (restart_engine(),))
pi.tap(95, 616, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', 'reply with exactly TIMEOUTPROBE')
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
tp.log('已发送；等待 25s 观察')
time.sleep(25.0)
W.shot('pb7_01_timeout')
ts = flat('pb7_after')
tp.log('超时后相关文本：')
for x in ts:
    if any(k in x for k in ('超时', '网络', '失败', '错误', 'timeout', 'Timeout')):
        tp.log('   %s' % x[:140])

# ③ 还原默认（5 分钟）
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('网络', region=(100, 200, 1200, 2300), maxarea=900 * 220)
ok2, box2 = W.tap_label('HTTP 空闲超时', region=(700, 200, 3200, 2300))
time.sleep(1.5)
for nd in pi.clickables(pi.dump('pb7_opts2')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    if '默认' in b or '5 分钟' in b:
        pi.tap(nd['cx'], nd['cy'], 1.5)
        tp.log('已还原超时: %r' % b[:40])
        break
tp.log('重启引擎（还原后）-> %r' % (restart_engine(),))
tp.log('done')
