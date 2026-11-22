# -*- coding: utf-8 -*-
"""OP15：ISSUE-092 修复后 A/B —— 切换会话是否同步工作区（零成本，无模型调用）。

判据：**同一屏**里 ① 聊天页头 cwd（`_svc.cwdOverride`） ② 引擎栏「工作区」卡（`_ws.currentPath()`）**必须一致**。
流程：/cd → Download（基线）→ 在 Download 新建探针会话 → 切到 pi agent/default 组的 `hi`（**修复前此处页头停在 Download**）
     → 切回 Download 探针会话 → 收尾删除探针 + /cd 回 default。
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
    """返回 (页头路径, 引擎卡路径, 原始命中列表)。"""
    xml = pi.dump('op15_%s' % tag)
    head, card = [], []
    for nd in pi.nodes(xml):
        blob = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
        for m in re.findall(r'/storage/emulated/[0-9]/[A-Za-z0-9_./\- ]*', blob):
            m = m.strip().rstrip('.')
            if not m:
                continue
            x1, y1, x2, y2 = nd['box']
            cx = (x1 + x2) // 2
            if cx > 2400:
                card.append(m)
            elif y1 < 400:
                head.append(m)
    return (head[0] if head else None), (card[0] if card else None), (head[:2], card[:2])


def tap_session(pred, tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('op15_%s' % tag)
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if pred(d):
            pi.tap(nd['cx'], nd['cy'], 2.5)
            return d[:60]
    return None


def check(tag, expect):
    h, c, raw = read_both(tag)
    ok = (h == expect) and (c == expect)
    tp.log('%-22s header=%r card=%r  期望=%s  => %s' % (tag, h, c, expect, 'PASS' if ok else '**FAIL**'))
    if not ok:
        tp.log('     raw=%s' % (raw,))
    W.shot('op15_%s' % tag)
    return ok


tp.log('=== OP15 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
tp.log('shot_size=%s' % (pi.rotate('landscape'),))
W.fresh_app()

# 基线：切到 Download
pi.tap(*RAIL_CHAT, 1.6)
type_send('/cd %s' % DL)
check('01_cd_download', DL)

# 在 Download 新建探针会话（其 header.cwd = Download）
pi.tap(*RAIL_SESSIONS, 1.8)
xml = pi.dump('op15_new')
hit = None
for nd in pi.nodes(xml):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', '')
    if '新建' in b and nd['box'][2] - nd['box'][0] < 700:
        hit = nd
        break
tp.log('新建探针会话 -> %s' % (hit['box'] if hit else None,))
if hit:
    pi.tap(hit['cx'], hit['cy'], 2.5)
pi.tap(*RAIL_CHAT, 1.8)
check('02_new_in_download', DL)

# ① 修复前会失败的一步：切到 pi agent/default 组的会话
got = tap_session(lambda d: d.startswith('hi '), 's1')
tp.log('切到 hi 会话 -> %r' % got)
pi.tap(*RAIL_CHAT, 1.8)
ok1 = check('03_switch_to_default', DEF)

# ② 再切回 Download 组的探针会话
got2 = tap_session(lambda d: 'Download' in d and '工作区' in d, 's2')
tp.log('切回 Download 组会话 -> %r' % got2)
pi.tap(*RAIL_CHAT, 1.8)
ok2 = check('04_switch_back_download', DL)

# 收尾：删探针会话 + /cd 回 default
if got2:
    key = got2.split(' ')[0]
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('op15_del')
    tgt = None
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if 'Download' in d and '工作区' in d:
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
h, c, _ = read_both('99_restored')
tp.log('收尾 header=%r card=%r' % (h, c))
pi.rotate('landscape')
pi.restore_rotation()
tp.log('结果：步骤①=%s 步骤②=%s' % ('PASS' if ok1 else 'FAIL', 'PASS' if ok2 else 'FAIL'))
tp.log('done')
