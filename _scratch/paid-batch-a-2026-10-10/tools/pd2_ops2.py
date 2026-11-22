# -*- coding: utf-8 -*-
"""PD2（批次 D）：精确探测 导出回执 / 重命名对话框 / 分叉面板 / 克隆计数。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
LAND = (3200, 2136)
TARGET = 'reply'
NEWNAME = 'PD-RENAMED2'


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def flat(tag, wait=0.0):
    if wait:
        time.sleep(wait)
    try:
        return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.5)


def card_for(key, tag='pd2c'):
    pi.tap(*RAIL_SESSIONS, 1.8)
    for nd in pi.clickables(pi.dump(tag)):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if d.startswith(key):
            return nd
    return None


def session_titles():
    pi.tap(*RAIL_SESSIONS, 1.8)
    return [((nd.get('content-desc') or '')).replace('&#10;', ' ')[:40]
            for nd in pi.texts(pi.dump('pd2t'))] if hasattr(pi, 'texts') else [
        ((nd.get('content-desc') or '')).replace('&#10;', ' ')[:40] for nd in pi.nodes(pi.dump('pd2t'))
        if (nd.get('content-desc') or '').strip()]


tp.log('=== PD2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# ① 导出回执：点完立刻 dump（catch snackbar）
pi.tap(*RAIL_CHAT, 1.6)
W.tap_label('导出 HTML', region=(1900, 200, 3200, 2136))
ts = flat('pd2_export', wait=0.4)
tp.log('① t+0.4s: %s' % [x[:110] for x in ts if ('导出' in x or '.html' in x or '错误' in x)][:3])
ts2 = flat('pd2_export2', wait=1.2)
tp.log('① t+1.6s: %s' % [x[:110] for x in ts2 if ('导出' in x or '.html' in x or '错误' in x)][:3])

# ② 重命名：先看对话框内容
card = card_for(TARGET) or card_for('PD-')
tp.log('② 目标卡片 = %s' % (None if card is None else list(card['box']),))
if card is None:
    tp.log('!! 找不到目标卡片')
else:
    long_press(card['cx'], card['cy'])
    ok, _ = W.tap_label('重命名', region=(600, 200, 3200, 2136))
    time.sleep(1.4)
    dlg = flat('pd2_rename')
    tp.log('② 对话框文本：%s' % [d[:70] for d in dlg if d][:8])
    clk = [(nd['box'], ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')[:30])
           for nd in pi.clickables(pi.dump('pd2_rename2')) if nd['box'][1] > 900]
    tp.log('② 对话框可点项：%s' % clk[:8])
    W.shot('pd2_01_rename_dialog')

# ③ 分叉：看面板与选择后的结果
card2 = card_for(TARGET) or card_for('PD-')
if card2 is not None:
    long_press(card2['cx'], card2['cy'])
    ok, _ = W.tap_label('分叉', region=(600, 200, 3200, 2136))
    time.sleep(3.0)
    panel = flat('pd2_fork')
    tp.log('③ 分叉面板：%s' % [p[:70] for p in panel if '分叉' in p or '没有' in p][:3])
    clk2 = [(nd['box'], ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')[:40])
            for nd in pi.clickables(pi.dump('pd2_fork2'))]
    tp.log('③ 面板可点项：%s' % clk2[:6])
    W.shot('pd2_02_fork_panel')
tp.log('done')
