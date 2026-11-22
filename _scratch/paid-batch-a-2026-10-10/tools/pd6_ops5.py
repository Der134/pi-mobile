# -*- coding: utf-8 -*-
"""PD6（批次 D 收尾）：分叉跑到底 + 重命名**带字段回读**（判断输入是否落到字段）。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
LAND = (3200, 2136)
NEW = 'PD-RENAMED3'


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


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def first_card():
    pi.tap(*RAIL_SESSIONS, 1.8)
    for nd, b in dn('pd6_cards'):
        if nd.get('clickable') == 'true' and '·' in b:
            return b[:44], nd
    return None, None


def menu(card, label, tag):
    long_press(card['cx'], card['cy'])
    for nd, b in dn(tag):
        if b == label:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            return True
    return False


tp.log('=== PD6 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# ① 分叉跑到底
t, card = first_card()
tp.log('卡片 = %r' % t)
if card is not None and menu(card, '分叉', 'pd6_fm'):
    time.sleep(3.0)
    pts = [(list(nd['box']), b[:44]) for nd, b in dn('pd6_panel') if b]
    tp.log('分叉面板 = %s' % pts[:5])
    target = None
    for nd, b in dn('pd6_panel2'):
        if nd.get('clickable') == 'true' and nd['box'][1] > 1500 and len(b) > 6 and 'Scrim' not in b:
            target = nd
            break
    tp.log('选中项 = %s' % (None if target is None else list(target['box'])))
    if target is not None:
        pi.tap(target['cx'], target['cy'], 5.0)
        pi.tap(*RAIL_CHAT, 2.0)
        chat = [b for nd, b in dn('pd6_chat') if '分叉' in b or '已' in b or '新会话' in b]
        tp.log('① 分叉后聊天页文本 = %s' % chat[:3])
        pi.tap(*RAIL_SESSIONS, 1.8)
        cnt = len([1 for nd, b in dn('pd6_cnt') if nd.get('clickable') == 'true' and '·' in b])
        tp.log('① 分叉后会话数 = %d' % cnt)
        W.shot('pd6_01_forked')

# ② 重命名（字段回读）
t2, card2 = first_card()
if card2 is not None and menu(card2, '重命名', 'pd6_rm'):
    time.sleep(1.4)
    field = None
    for nd, b in dn('pd6_dlg'):
        if nd.get('clickable') == 'true' and 400 < nd['box'][2] - nd['box'][0] < 700 and nd['box'][1] < 900:
            field = (nd, b)
            break
    tp.log('② 字段前 = %r' % (None if field is None else field[1][:40]))
    if field is not None:
        nd = field[0]
        pi.tap(nd['cx'], nd['cy'], 1.2)
        ime = pi.sh('dumpsys', 'input_method').count('mInputShown=true')
        tp.log('② 点击后 IME shown 计数 = %s' % ime)
        pi.sh('input', 'keyevent', '123')
        for _ in range(45):
            pi.sh('input', 'keyevent', '67')
        time.sleep(0.6)
        after_clear = [b[:40] for n2, b in dn('pd6_dlg2')
                       if n2.get('clickable') == 'true' and 400 < n2['box'][2] - n2['box'][0] < 700 and n2['box'][1] < 900]
        tp.log('② 清空后字段 = %s' % after_clear)
        pi.sh('input', 'text', NEW)
        time.sleep(1.0)
        after_type = [b[:40] for n2, b in dn('pd6_dlg3')
                      if n2.get('clickable') == 'true' and 400 < n2['box'][2] - n2['box'][0] < 700 and n2['box'][1] < 900]
        tp.log('② 输入后字段 = %s' % after_type)
        okb = None
        for n2, b in dn('pd6_dlg4'):
            if b in ('确定', '保存') and n2.get('clickable') == 'true':
                okb = n2
                break
        if okb is not None:
            pi.tap(okb['cx'], okb['cy'], 2.5)
            t3, _ = first_card()
            tp.log('② 改名后第一张卡 = %r（含 %s = %s）' % (t3, NEW, (t3 or '').startswith(NEW)))
            W.shot('pd6_02_renamed')
tp.log('done')
