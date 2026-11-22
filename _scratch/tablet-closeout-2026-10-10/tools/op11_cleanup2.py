# -*- coding: utf-8 -*-
"""OP11：收尾还原（竖屏）—— 删除 3 个探针会话 + 工作区回 pi agent/default + 复检。

注意：竖屏/横屏坐标不同 ⇒ 全部走 dump 定位；**禁用 BACK**。
"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_ENGINE = (95, 310)


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.8)


def delete_one(key):
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('op11_s')
    tgt = None
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if key in d:
            tgt = nd
            break
    if tgt is None:
        return 'not-found'
    long_press(tgt['cx'], tgt['cy'])
    ok, box = W.tap_label('删除会话', region=(200, 200, 2136, 3190))
    if not ok:
        return 'no-menu'
    time.sleep(1.4)
    ok2, box2 = W.tap_label('删除', region=(200, 200, 2136, 3190))
    time.sleep(1.8)
    return 'deleted' if ok2 else 'no-confirm'


tp.log('=== OP11 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

for key in ('call the echo tool', 'read /sdcard/Download/f5pic', '%2Ftree'):
    tp.log('删除 %r -> %s' % (key, delete_one(key)))
W.shot('op11_01_sessions_clean')

# 工作区还原：引擎页 → 工作区卡 → 选 pi agent/default
pi.tap(*RAIL_ENGINE, 1.8)
xml = pi.dump('op11_engine')
card = None
for nd in pi.clickables(xml):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
    if '/storage/' in b and 'GUI' in b:
        card = nd
        break
tp.log('工作区卡 -> %r' % (card['box'] if card else None,))
if card:
    pi.tap(card['cx'], card['cy'], 2.2)
    px = pi.dump('op11_picker')
    for nd in pi.clickables(px):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        tp.log('   picker: %s %r' % (nd['box'], b[:70]))
    ok = False
    for nd in pi.clickables(px):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if 'pi agent/default' in b and 'Download' not in b:
            pi.tap(nd['cx'], nd['cy'], 3.0)
            ok = True
            break
    tp.log('选 pi agent/default -> %s' % ok)
    time.sleep(2.0)
    W.shot('op11_02_after_ws')

# 复检
pi.tap(*RAIL_SESSIONS, 1.8)
xs = [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ') for nd in pi.nodes(pi.dump('op11_check'))]
hits = [k for k in ('call the echo tool', 'read /sdcard/Download/f5pic', '%2Ftree') if any(k in x for x in xs)]
tp.log('残留探针会话 = %s' % hits)
ws = [x.strip()[:60] for x in xs if '工作区 ·' in x or '工作区 ' in x]
tp.log('工作区分组 = %s' % ws[:4])
W.shot('op11_03_final')
tp.log('done')
