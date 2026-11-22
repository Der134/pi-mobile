# -*- coding: utf-8 -*-
"""PD7（ISSUE-095 验证）：重命名会话 → 聊天页顶栏 + 会话列表标题**当场改名**（v1.2.19）。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
LAND = (3200, 2136)
NEW = 'PD-NAMED'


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


def first_card(tag='pd7_cards'):
    pi.tap(*RAIL_SESSIONS, 1.8)
    for nd, b in dn(tag):
        if nd.get('clickable') == 'true' and '·' in b:
            return b[:44], nd
    return None, None


tp.log('=== PD7 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

t0, card = first_card()
tp.log('起始第一张卡 = %r' % t0)

# 会话页 → 长按 → 重命名
if card is not None:
    long_press(card['cx'], card['cy'])
    hit = None
    for nd, b in dn('pd7_menu'):
        if b == '重命名':
            hit = nd
            break
    tp.log('菜单命中重命名 = %s' % (hit is not None))
    if hit is not None:
        pi.tap(hit['cx'], hit['cy'], 1.6)
        time.sleep(1.3)
        field = okb = None
        for nd, b in dn('pd7_dlg'):
            if nd.get('clickable') == 'true' and 400 < nd['box'][2] - nd['box'][0] < 700 and nd['box'][1] < 900:
                field = (nd, b)
            if b in ('确定', '保存') and nd.get('clickable') == 'true':
                okb = (nd, b)
        tp.log('字段=%r 确认按钮=%s' % (None if field is None else field[1][:30],
                                       None if okb is None else okb[1]))
        if field and okb:
            pi.tap(field[0]['cx'], field[0]['cy'], 1.1)
            pi.sh('input', 'keyevent', '123')
            for _ in range(45):
                pi.sh('input', 'keyevent', '67')
            pi.sh('input', 'text', NEW)
            time.sleep(1.0)
            # 重新 dump 取确认按钮坐标（键盘会顶偏）
            okb2 = None
            for nd, b in dn('pd7_dlg2'):
                if b in ('确定', '保存') and nd.get('clickable') == 'true':
                    okb2 = nd
            tp.log('确认(新坐标)=%s' % (None if okb2 is None else list(okb2['box'])))
            if okb2 is not None:
                pi.tap(okb2['cx'], okb2['cy'], 3.0)
            toast = [b for nd, b in dn('pd7_toast') if '重命名' in b or '失败' in b]
            tp.log('回执 = %s' % toast[:2])
            t1, _ = first_card('pd7_after')
            tp.log('列表第一张卡 = %r（含 %s = %s）' % (t1, NEW, (t1 or '').startswith(NEW)))
            W.shot('pd7_01_list_renamed')
            # 打开该会话看顶栏
            _, card2 = first_card('pd7_after2')
            if card2 is not None:
                pi.tap(card2['cx'], card2['cy'], 2.5)
                pi.tap(*RAIL_CHAT, 1.8)
                head = [b for nd, b in dn('pd7_chat') if NEW in b]
                tp.log('聊天页顶栏含新名 = %s' % [h[:50] for h in head[:2]])
                W.shot('pd7_02_chat_header')
tp.log('done')
