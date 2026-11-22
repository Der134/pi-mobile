# -*- coding: utf-8 -*-
"""OP17：ISSUE-092 A/B（方向无关度量 + **每阶段断言方向**，AGENTS §5.3 新规）。"""
import re
import time

import tp
import pi
import w2_walkthrough as W

RAIL_CHAT = (95, 616)
RAIL_SESSIONS = (95, 463)
COMPOSER = (1735, 1970)          # 横屏
DL = '/storage/emulated/0/Download'
DEF = '/storage/emulated/0/pi agent/default'
TAIL_DL, TAIL_DEF = '0/Download', 'pi agent/default'
LAND = (3200, 2136)


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def ensure_landscape():
    pi.rotate('landscape')
    sz = pi.shot_size()
    if sz != LAND:
        tp.log('!! 方向断言失败：%s（期望 %s）' % (sz, LAND))
        return False
    return True


def type_send(text, wait=4.0):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def read_both(tag):
    """方向无关：页头 = 含 `…/` 的最上节点；卡片 = 含 `/storage/` + `GUI` 的节点。"""
    xml = pi.dump('op17_%s' % tag)
    head = head_y = None
    card = None
    raw = []
    for nd in pi.nodes(xml):
        blob = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
        x1, y1, x2, y2 = nd['box']
        if '…/' in blob and (head is None or y1 < head_y):
            # 页头短路径：取 `…/` 之后到节点文本末尾
            cand = blob.split('…/')[-1].strip()
            if cand and '工作区' not in cand:
                head, head_y = cand, y1
        if card is None and 'GUI' in blob and '/storage/' in blob:
            card = blob.split('/storage/emulated/0/', 1)[-1].split(' GUI')[0].strip()
        if '/storage/' in blob or '…/' in blob:
            raw.append((nd['box'], blob.strip()[:70]))
    return head, card, raw


def check(tag, expect, shot=True):
    h, c, raw = read_both(tag)
    hh, cc = (h or '').strip(), (c or '').strip()
    ok = (hh == expect) and (cc == expect)
    tp.log('%-24s header=%r card=%r 期望=%r => %s' % (tag, hh, cc, expect, 'PASS' if ok else '**FAIL**'))
    if not ok:
        for b, s in raw[:6]:
            tp.log('     raw %s %r' % (b, s))
    if shot:
        W.shot('op17_%s' % tag)
    return ok


def tap_session(pred, tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('op17_%s' % tag)
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if pred(d):
            pi.tap(nd['cx'], nd['cy'], 2.6)
            return d[:50]
    return None


tp.log('=== OP17 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not ensure_landscape():
    tp.log('abort')
    raise SystemExit(1)

pi.tap(*RAIL_CHAT, 1.6)
type_send('/cd %s' % DEF)
a = check('01_cd_default', TAIL_DEF)

got = tap_session(lambda d: '（无文本消息）' in d, 's_dl')
tp.log('切到 Download 组探针会话 -> %r' % got)
pi.tap(*RAIL_CHAT, 1.8)
b = check('02_switch_to_download', TAIL_DL)

got2 = tap_session(lambda d: d.startswith('hi '), 's_def')
tp.log('切到 pi agent/default 组 hi -> %r' % got2)
pi.tap(*RAIL_CHAT, 1.8)
c = check('03_switch_to_default', TAIL_DEF)

# 收尾：删探针 + /cd 回 default
pi.tap(*RAIL_SESSIONS, 1.8)
xml = pi.dump('op17_del')
tgt = None
for nd in pi.clickables(xml):
    d = (nd.get('content-desc') or '').replace('&#10;', ' ')
    if '（无文本消息）' in d:
        tgt = nd
        break
if tgt:
    long_press(tgt['cx'], tgt['cy'])
    okm, _ = W.tap_label('删除会话', region=(600, 200, 3200, 2200))
    time.sleep(1.3)
    okc, _ = W.tap_label('删除', region=(600, 200, 3200, 2200))
    tp.log('删探针会话 menu=%s confirm=%s' % (okm, okc))
pi.tap(*RAIL_CHAT, 1.6)
type_send('/cd %s' % DEF)
pi.tap(*RAIL_CHAT, 1.8)
d = check('99_restored', TAIL_DEF)
pi.restore_rotation()
tp.log('结果：/cd=%s →Download=%s →default=%s 还原=%s' % (
    'PASS' if a else 'FAIL', 'PASS' if b else 'FAIL', 'PASS' if c else 'FAIL', 'PASS' if d else 'FAIL'))
tp.log('done')
