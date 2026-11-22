# -*- coding: utf-8 -*-
"""PD1（批次 D，零成本）：导出 HTML 回执 + 重命名 + 克隆 + 分叉 逐项跑到底（每步断言）。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
LAND = (3200, 2136)
TARGET = 'reply'          # 当前探针会话（超时样本留下的）
NEWNAME = 'PD-RENAMED'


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


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def card_for(key, tag='pd1'):
    pi.tap(*RAIL_SESSIONS, 1.8)
    for nd in pi.clickables(pi.dump(tag)):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if d.startswith(key):
            return nd
    return None


def menu_action(card, label, tag='pd1m'):
    long_press(card['cx'], card['cy'])
    ok, box = W.tap_label(label, region=(600, 200, 3200, 2136))
    return ok, box


tp.log('=== PD1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    tp.log('!! 前台不是 pipocket')
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# ① 导出 HTML（引擎栏按钮；会话已打开）
pi.tap(*RAIL_CHAT, 1.6)
ok, box = W.tap_label('导出 HTML', region=(1900, 200, 3200, 2136))
tp.log('① 导出 HTML 按钮 -> %s %s' % (ok, box))
time.sleep(2.5)
ts = flat('pd1_export')
hits = [x for x in ts if '导出' in x or '.html' in x or '已导出' in x or '失败' in x]
tp.log('① 回执：%s' % [h[:110] for h in hits[:3]])
W.shot('pd1_01_export')

# ② 重命名
card = card_for(TARGET)
tp.log('② 目标卡片 = %s' % (None if card is None else card['box'],))
if card:
    ok, box = menu_action(card, '重命名')
    tp.log('② 打开重命名 -> %s %s' % (ok, box))
    time.sleep(1.2)
    if ok:
        pi.tap(1600, 1100, 0.8)                     # 输入框
        pi.sh('input', 'keyevent', '123')
        for _ in range(40):
            pi.sh('input', 'keyevent', '67')        # 清空
        pi.sh('input', 'text', NEWNAME)
        time.sleep(0.6)
        okc, _ = W.tap_label('确定', region=(900, 200, 3200, 2136))
        if not okc:
            okc, _ = W.tap_label('保存', region=(900, 200, 3200, 2136))
        time.sleep(2.0)
        after = flat('pd1_ren')
        tp.log('② 改名生效 = %s（命中 %s）' % (any(NEWNAME in x for x in after),
                                               [x[:40] for x in after if NEWNAME in x][:1]))
        W.shot('pd1_02_rename')

# ③ 克隆
card = card_for(NEWNAME) or card_for(TARGET)
if card:
    ok, box = menu_action(card, '克隆')
    tp.log('③ 克隆 -> %s %s' % (ok, box))
    time.sleep(4.0)
    after = flat('pd1_clone')
    cnt = sum(1 for x in after if NEWNAME in x or TARGET in x)
    tp.log('③ 克隆后同名/同源卡片数 = %d' % cnt)
    W.shot('pd1_03_clone')

# ④ 分叉
card = card_for(NEWNAME) or card_for(TARGET)
if card:
    ok, box = menu_action(card, '分叉')
    tp.log('④ 分叉 -> %s %s' % (ok, box))
    time.sleep(3.0)
    pts = [x for x in flat('pd1_fork') if '选择分叉起点' in x or '没有可分叉' in x]
    tp.log('④ 分叉面板：%s' % [p[:60] for p in pts[:2]])
    if pts and '选择分叉起点' in pts[0]:
        opts = [nd for nd in pi.clickables(pi.dump('pd1_fork2'))]
        if len(opts) > 1:
            pi.tap(opts[1]['cx'], opts[1]['cy'], 3.0)     # 第一个分叉起点（跳过标题位）
        tp.log('④ 选择起点后文本：%s' % [x[:80] for x in flat('pd1_fork3') if '分叉' in x or '已' in x][:2])
    W.shot('pd1_04_fork')
tp.log('done')
