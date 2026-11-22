# -*- coding: utf-8 -*-
"""PD4（批次 D）：重命名 / 克隆 / 分叉 **结果**逐项证实（按钮用 dump 坐标点，不靠文本搜索）。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
LAND = (3200, 2136)
SRC = 'reply with exactly EXPORTOK'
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


def nodes(tag, region=None):
    try:
        out = []
        for nd in pi.nodes(pi.dump(tag)):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            if region and not (region[0] <= nd['box'][0] and nd['box'][1] >= region[1]):
                continue
            out.append((nd, b))
        return out
    except Exception:
        return []


def titles(tag='pd4_cards'):
    pi.tap(*RAIL_SESSIONS, 1.8)
    out = []
    for nd in pi.clickables(pi.dump(tag)):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if d.strip():
            out.append(d[:50])
    return out


def open_menu(key, label, tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    card = None
    for nd in pi.clickables(pi.dump(tag)):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if d.startswith(key):
            card = nd
            break
    if card is None:
        return 'card-not-found'
    long_press(card['cx'], card['cy'])
    item = None
    for nd, b in nodes(tag + 'm'):
        if b == label or b.startswith(label):
            item = nd
            break
    if item is None:
        return 'menu-item-not-found'
    pi.tap(item['cx'], item['cy'], 1.5)
    return 'opened'


tp.log('=== PD4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

base = titles()
tp.log('起始会话数 = %d；前 3: %s' % (len(base), base[:3]))

# ① 重命名
r = open_menu(SRC, '重命名', 'pd4_ren')
tp.log('① 重命名入口: %s' % r)
if r == 'opened':
    time.sleep(1.3)
    dlg = nodes('pd4_ren_dlg')
    tp.log('① 对话框: %s' % [(list(nd['box']), b[:24]) for nd, b in dlg if b][:6])
    field = None
    for nd, b in dlg:
        if b == SRC or (SRC[:20] in b and nd['box'][2] - nd['box'][0] > 400):
            field = nd
            break
    if field is None:
        for nd, b in dlg:
            if nd['box'][1] > 900 and nd['box'][2] - nd['box'][0] > 700:
                field = nd
                break
    ok_btn = None
    for nd, b in dlg:
        if b in ('确定', '保存', 'OK'):
            ok_btn = nd
            break
    tp.log('① 输入框=%s 确定=%s' % (None if field is None else list(field['box']),
                                   None if ok_btn is None else list(ok_btn['box'])))
    if field and ok_btn:
        pi.tap(field['cx'], field['cy'], 0.9)
        pi.sh('input', 'keyevent', '123')
        for _ in range(40):
            pi.sh('input', 'keyevent', '67')
        pi.sh('input', 'text', NEW)
        time.sleep(0.8)
        pi.tap(ok_btn['cx'], ok_btn['cy'], 2.5)
        after = titles('pd4_ren_after')
        tp.log('① 改名后: %s（命中 %s）' % (after[:4], any(a.startswith(NEW) for a in after)))
        W.shot('pd4_01_renamed')

# ② 克隆
before = titles()
r2 = open_menu(NEW, '克隆', 'pd4_clone')
time.sleep(4.0)
after2 = titles('pd4_clone_after')
tp.log('② 克隆入口=%s 前=%d 后=%d（同名数 %d）' % (
    r2, len(before), len(after2), sum(1 for a in after2 if a.startswith(NEW))))
W.shot('pd4_02_cloned')

# ③ 分叉
r3 = open_menu(NEW, '分叉', 'pd4_fork')
time.sleep(3.0)
panel = [(list(nd['box']), b[:40]) for nd, b in nodes('pd4_fork_panel') if b][:6]
tp.log('③ 分叉入口=%s 面板: %s' % (r3, panel))
clk = [(list(nd['box']), ((nd.get('content-desc') or '') + (nd.get('text') or ''))[:40])
       for nd in pi.clickables(pi.dump('pd4_fork_clk'))]
tp.log('③ 面板可点: %s' % clk[:6])
if len(clk) > 0:
    tgt = None
    for box, b in clk:
        if b.strip() and '重命名' not in b and '分叉' not in b:
            tgt = box
            break
    if tgt:
        pi.tap((tgt[0] + tgt[2]) // 2, (tgt[1] + tgt[3]) // 2, 4.0)
        tp.log('③ 已选起点 %s' % tgt)
after3 = titles('pd4_fork_after')
tp.log('③ 分叉后会话数=%d 前 3: %s' % (len(after3), after3[:3]))
pi.tap(*RAIL_CHAT, 1.8)
cur = [((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')[:70]
       for nd in pi.nodes(pi.dump('pd4_chat'))]
tp.log('③ 聊天页可见: %s' % [c for c in cur if '分叉' in c or '已' in c][:3])
W.shot('pd4_03_forked')
tp.log('done')
