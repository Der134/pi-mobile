# -*- coding: utf-8 -*-
"""OP16：ISSUE-092 修复后 A/B（修正度量）。

度量口径（横屏 4pane，取自 screenshot 实测）：
  ① 聊天页头 cwd = 聊天栏页头带内的 `…/<尾两段>`（**短路径**，`SessionManager.shortCwd`）
  ② 引擎栏「工作区」卡 = 右栏（x>2500）含 `GUI` 的节点文本，**切到 ` GUI` 之前**
判据：两处的「尾两段」逐字相同。
"""
import re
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


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def type_send(text, wait=4.0):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def read_both(tag):
    """返回 (页头尾段, 卡片尾段, 原始)。"""
    xml = pi.dump('op16_%s' % tag)
    head = card = None
    raw = []
    for nd in pi.nodes(xml):
        blob = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
        x1, y1, x2, y2 = nd['box']
        if head is None and x1 > 1100 and x2 < 2600 and 120 < y1 < 280 and '…/' in blob:
            head = blob.split('…/')[-1].strip()
        if card is None and x1 > 2500 and 'GUI' in blob and '/storage/' in blob:
            card = blob.split('/storage/emulated/0/', 1)[-1].split(' GUI')[0].strip()
        if '/storage/' in blob or '…/' in blob:
            raw.append((nd['box'], blob.strip()[:70]))
    return head, card, raw


def check(tag, expect):
    h, c, raw = read_both(tag)
    hh, cc = (h or '').strip(), (c or '').strip()
    ok = (hh == expect) and (cc == expect)
    tp.log('%-24s header=%r card=%r 期望尾段=%r => %s' % (tag, hh, cc, expect, 'PASS' if ok else '**FAIL**'))
    if not ok:
        for b, s in raw[:6]:
            tp.log('     raw %s %r' % (b, s))
    W.shot('op16_%s' % tag)
    return ok


def tap_session(pred, tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('op16_%s' % tag)
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if pred(d):
            pi.tap(nd['cx'], nd['cy'], 2.6)
            return d[:50]
    return None


tp.log('=== OP16 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
tp.log('shot_size=%s' % (pi.rotate('landscape'),))
W.fresh_app()

pi.tap(*RAIL_CHAT, 1.6)
type_send('/cd %s' % DL)
a = check('01_cd_download', TAIL_DL)

got = tap_session(lambda d: d.startswith('hi '), 's1')
tp.log('切到 hi -> %r' % got)
pi.tap(*RAIL_CHAT, 1.8)
b = check('02_switch_to_default', TAIL_DEF)

got2 = tap_session(lambda d: '（无文本消息）' in d or 'Download' in d, 's2')
tp.log('切回 Download 组 -> %r' % got2)
pi.tap(*RAIL_CHAT, 1.8)
c = check('03_switch_back_download', TAIL_DL)

# 收尾：删探针会话 + /cd 回 default
pi.tap(*RAIL_SESSIONS, 1.8)
xml = pi.dump('op16_del')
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
tp.log('结果：/cd=%s 切到default=%s 切回Download=%s 还原=%s' % (
    'PASS' if a else 'FAIL', 'PASS' if b else 'FAIL', 'PASS' if c else 'FAIL', 'PASS' if d else 'FAIL'))
tp.log('done')
