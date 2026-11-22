# -*- coding: utf-8 -*-
"""OP18：ISSUE-092 最终 A/B（无探针会话版；路径口径 = `/storage/emulated/` 之后）。

① `/cd DEF`             ⇒ 页头/卡片 均 `pi agent/default`
② `/cd DL`              ⇒ 页头/卡片 均 `0/Download`
③ **切到 pi agent/default 组的会话** ⇒ 页头/卡片 均 `pi agent/default`  ← **修复前页头会停在 Download**
④ 收尾 `/cd DEF`        ⇒ 还原
"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_CHAT = (95, 616)
RAIL_SESSIONS = (95, 463)
COMPOSER = (1735, 1970)
DL = '/storage/emulated/0/Download'
DEF = '/storage/emulated/0/pi agent/default'
TAIL_DL, TAIL_DEF = '0/Download', 'pi agent/default'
LAND = (3200, 2136)


def ensure_landscape():
    pi.rotate('landscape')
    sz = pi.shot_size()
    if sz != LAND:
        tp.log('!! 方向断言失败：%s' % (sz,))
        return False
    return True


def type_send(text, wait=4.0):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def read_both(tag):
    xml = pi.dump('op18_%s' % tag)
    head = head_y = None
    card = None
    raw = []
    for nd in pi.nodes(xml):
        blob = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
        x1, y1, x2, y2 = nd['box']
        if '…/' in blob and (head is None or y1 < head_y):
            cand = blob.split('…/')[-1].strip()
            if cand and '工作区' not in cand:
                head, head_y = cand, y1
        if card is None and 'GUI' in blob and '/storage/' in blob:
            card = blob.split('/storage/emulated/', 1)[-1].split(' GUI')[0].strip()
        if 'GUI' in blob or '…/' in blob:
            raw.append((nd['box'], blob.strip()[:70]))
    return head, card, raw


def norm(p):
    """归一化：取末两段（页头是 `…/` 短路径、卡片是完整路径 + ` GUI` 后缀）。"""
    return '/'.join((p or '').strip().split('/')[-2:])


def check(tag, expect, shot=True):
    h, c, raw = read_both(tag)
    hh, cc = norm(h), norm(c)
    ok = (hh == norm(expect)) and (cc == norm(expect))
    tp.log('%-26s header=%r card=%r 期望=%r => %s' % (tag, hh, cc, norm(expect), 'PASS' if ok else '**FAIL**'))
    if not ok:
        for b, s in raw[:6]:
            tp.log('     raw %s %r' % (b, s))
    if shot:
        W.shot('op18_%s' % tag)
    return ok


def tap_session(pred, tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('op18_%s' % tag)
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if pred(d):
            pi.tap(nd['cx'], nd['cy'], 2.6)
            return d[:50]
    return None


tp.log('=== OP18 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not ensure_landscape():
    raise SystemExit(1)

pi.tap(*RAIL_CHAT, 1.6)
type_send('/cd %s' % DEF)
a = check('01_cd_default', TAIL_DEF)

type_send('/cd %s' % DL)
b = check('02_cd_download', TAIL_DL)

got = tap_session(lambda d: d.startswith('hi '), 's_def')
tp.log('切到 pi agent/default 组会话 hi -> %r' % got)
pi.tap(*RAIL_CHAT, 1.8)
c = check('03_switch_to_default', TAIL_DEF)

type_send('/cd %s' % DEF)
pi.tap(*RAIL_CHAT, 1.6)
d = check('99_restored', TAIL_DEF)
pi.restore_rotation()
tp.log('结果：/cd DEF=%s /cd DL=%s 切会话同步=%s 还原=%s' % (
    'PASS' if a else 'FAIL', 'PASS' if b else 'FAIL', 'PASS' if c else 'FAIL', 'PASS' if d else 'FAIL'))
tp.log('done')
