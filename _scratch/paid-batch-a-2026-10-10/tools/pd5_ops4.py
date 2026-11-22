# -*- coding: utf-8 -*-
"""PD5（批次 D）：重命名 / 克隆 / 分叉 —— 所有点击前**重新 dump 取坐标**（软键盘会顶偏对话框）。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
LAND = (3200, 2136)
NEW = 'PD-RENAMED'


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def dump_nodes(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def find(nodes, pred):
    for nd, b in nodes:
        if pred(nd, b):
            return nd, b
    return None, None


def card_title():
    """第一张会话卡的标题（会话页）。"""
    pi.tap(*RAIL_SESSIONS, 1.8)
    nd, b = find(dump_nodes('pd5_cards'), lambda n, s: n.get('clickable') == 'true' and len(s) > 5 and '·' in s)
    return (b[:40] if b else None), nd


def tap_card_menu(card, label, tag):
    long_press(card['cx'], card['cy'])
    nd, b = find(dump_nodes(tag + '_menu'), lambda n, s: s == label or s.startswith(label))
    if nd is None:
        return None
    pi.tap(nd['cx'], nd['cy'], 1.6)
    return (nd, b)


tp.log('=== PD5 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

title0, card0 = card_title()
tp.log('起始第一张卡: %r' % title0)

# ① 重命名
if card0 is not None:
    tp.log('① 菜单 -> 重命名: %s' % (tap_card_menu(card0, '重命名', 'pd5_ren') is not None))
    time.sleep(1.2)
    dlg = dump_nodes('pd5_ren_dlg')
    field, ftext = find(dlg, lambda n, s: n.get('clickable') == 'true' and 400 < n['box'][2] - n['box'][0] < 700 and n['box'][1] < 700)
    if field is None:
        field, ftext = find(dlg, lambda n, s: n.get('clickable') == 'true' and s == (title0 or '')[:20])
    tp.log('① 输入框: %r %s' % (ftext, None if field is None else list(field['box'])))
    if field is not None:
        pi.tap(field['cx'], field['cy'], 1.0)
        pi.sh('input', 'keyevent', '123')
        for _ in range(45):
            pi.sh('input', 'keyevent', '67')
        pi.sh('input', 'text', NEW)
        time.sleep(1.2)
        dlg2 = dump_nodes('pd5_ren_dlg2')            # **重新 dump**（键盘已顶偏布局）
        okb, oktext = find(dlg2, lambda n, s: s in ('确定', '保存') and n.get('clickable') == 'true')
        tp.log('① 确定(新坐标): %r %s' % (oktext, None if okb is None else list(okb['box'])))
        if okb is not None:
            pi.tap(okb['cx'], okb['cy'], 2.5)
            t1, _ = card_title()
            tp.log('① 改名后第一张卡: %r（含 %s = %s）' % (t1, NEW, (t1 or '').startswith(NEW)))
            W.shot('pd5_01_renamed')

# ② 克隆（对第一张卡）
t2, card2 = card_title()
tp.log('② 当前第一张卡: %r' % t2)
if card2 is not None:
    n_before = len([1 for nd, b in dump_nodes('pd5_cnt1') if nd.get('clickable') == 'true' and '·' in b])
    tp.log('② 菜单 -> 克隆: %s' % (tap_card_menu(card2, '克隆', 'pd5_clone') is not None))
    time.sleep(5.0)
    pi.tap(*RAIL_SESSIONS, 1.8)
    cards = [b for nd, b in dump_nodes('pd5_cnt2') if nd.get('clickable') == 'true' and '·' in b]
    tp.log('② 克隆前 %d → 后 %d；同名 %d' % (n_before, len(cards),
                                            sum(1 for c in cards if (t2 or '')[:20] in c)))
    W.shot('pd5_02_cloned')

# ③ 分叉（对第一张卡；面板里选第一个"非按钮"条目）
t3, card3 = card_title()
if card3 is not None:
    tp.log('③ 菜单 -> 分叉: %s' % (tap_card_menu(card3, '分叉', 'pd5_fork') is not None))
    time.sleep(3.0)
    panel = [(list(nd['box']), b[:50]) for nd, b in dump_nodes('pd5_fork_panel') if b][:8]
    tp.log('③ 面板: %s' % panel)
    cand = None
    for nd, b in dump_nodes('pd5_fork_clk'):
        if nd.get('clickable') == 'true' and nd['box'][1] > 500 and len(b) > 6:
            cand = nd
            break
    tp.log('③ 选中条目: %s' % (None if cand is None else (list(cand['box']),
                                ((cand.get('content-desc') or '') + (cand.get('text') or ''))[:40])))
    if cand is not None:
        pi.tap(cand['cx'], cand['cy'], 4.5)
        pi.tap(*RAIL_SESSIONS, 1.8)
        cards3 = [b for nd, b in dump_nodes('pd5_cnt3') if nd.get('clickable') == 'true' and '·' in b]
        tp.log('③ 分叉后会话数 = %d' % len(cards3))
        pi.tap(*RAIL_CHAT, 2.0)
        cur = [b for nd, b in dump_nodes('pd5_chat') if '分叉' in b or '已切换' in b or '已分叉' in b]
        tp.log('③ 聊天页回执: %s' % cur[:2])
    W.shot('pd5_03_forked')
tp.log('done')
