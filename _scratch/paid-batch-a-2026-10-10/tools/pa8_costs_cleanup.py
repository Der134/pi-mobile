# -*- coding: utf-8 -*-
"""PA8：采集本轮真实调用花费（会话卡费用）+ 设备还原（关诊断开关、删探针会话与 /sdcard 夹具）。"""
import re
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def cards():
    pi.tap(*RAIL_SESSIONS, 1.8)
    out = []
    for nd in pi.nodes(pi.dump('pa8_cards')):
        b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if re.search(r'(\$\d|<\$0\.01)', b) and re.search(r'\d+\s*条', b):
            out.append(b[:120])
    seen, uniq = set(), []
    for c in out:
        k = c[:40]
        if k not in seen:
            seen.add(k)
            uniq.append(c)
    return uniq


def delete_one(key):
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('pa8_s')
    tgt = None
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if key in d:
            tgt = nd
            break
    if tgt is None:
        return 'not-found'
    long_press(tgt['cx'], tgt['cy'])
    ok, _ = W.tap_label('删除会话', region=(600, 200, 3200, 2200))
    if not ok:
        return 'no-menu'
    time.sleep(1.3)
    ok2, _ = W.tap_label('删除', region=(600, 200, 3200, 2200))
    time.sleep(1.6)
    return 'deleted' if ok2 else 'no-confirm'


tp.log('=== PA8 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

tp.log('--- 本轮相关会话与花费 ---')
for c in cards():
    tp.log('  %s' % c)
W.shot('pa8_00_costs')

tp.log('--- 清理探针会话 ---')
for key in ('a3big', 'a3big2', 'pa3pic', 'reply with exactly PA1OK'):
    tp.log('  删 %r -> %s' % (key, delete_one(key)))
W.shot('pa8_01_after_delete')
tp.log('--- 清理后会话 ---')
for c in cards():
    tp.log('  %s' % c)

# 关诊断开关（回出厂默认）
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('压缩与重试', region=(100, 200, 1400, 2300), maxarea=900 * 220)
xml = pi.dump('pa8_sw')
sws = sorted([nd for nd in pi.clickables(xml)
              if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
              and nd['box'][3] - nd['box'][1] < 220], key=lambda n: n['box'][1])
for i, nd in enumerate(sws):
    tp.log('  开关[%d] %s checked=%s' % (i, nd['box'], nd.get('checked')))
if len(sws) >= 3 and sws[2].get('checked') == 'true':
    pi.tap(sws[2]['cx'], sws[2]['cy'], 2.2)
    sws2 = sorted([nd for nd in pi.clickables(pi.dump('pa8_sw2'))
                   if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
                   and nd['box'][3] - nd['box'][1] < 220], key=lambda n: n['box'][1])
    tp.log('  诊断开关已还原 -> checked=%s' % (sws2[2].get('checked') if len(sws2) >= 3 else None))

pi.sh('rm', '-f', '/sdcard/Download/a3big.jsonl', '/sdcard/Download/a3big2.jsonl', '/sdcard/Download/pa3pic.png')
tp.log('sdcard 残留 = %r' % pi.sh('ls', '/sdcard/Download/').count('a3big'))
pi.rotate('landscape')
pi.restore_rotation()
tp.log('done')
