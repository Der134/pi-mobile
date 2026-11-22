# -*- coding: utf-8 -*-
"""PA5：打开 compact 诊断开关（B15）→ 重启引擎使其生效 → 复读确认。"""
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)


def switches():
    xml = pi.dump('pa5_sw')
    out = [nd for nd in pi.clickables(xml)
           if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
           and nd['box'][3] - nd['box'][1] < 220]
    return sorted(out, key=lambda n: n['box'][1])


tp.log('=== PA5 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != LAND:
    pi.rotate('landscape')
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('压缩与重试', region=(100, 200, 1400, 2300), maxarea=900 * 220)
sws = switches()
for i, nd in enumerate(sws):
    tp.log('  [%d] %s checked=%s' % (i, nd['box'], nd.get('checked')))
if len(sws) >= 3:
    d = sws[2]
    if d.get('checked') != 'true':
        pi.tap(d['cx'], d['cy'], 2.2)
        s2 = switches()
        tp.log('拨后诊断开关 checked=%s' % (s2[2].get('checked') if len(s2) >= 3 else None))
    else:
        tp.log('诊断开关已经是 ON')
W.shot('pa5_00_diag_on')

# 重启引擎（诊断键「重启引擎生效」）
pi.tap(95, 310, 1.8)                      # rail 引擎
ok, box = W.tap_label('停止引擎', region=(1900, 200, 3200, 2136))
tp.log('停止引擎 -> %s %s' % (ok, box))
time.sleep(4.0)
ok2, box2 = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
if not ok2:
    ok2, box2 = W.tap_label('启动', region=(900, 200, 3200, 2136), maxarea=900 * 200)
tp.log('启动引擎 -> %s %s' % (ok2, box2))
time.sleep(8.0)
W.shot('pa5_01_engine_restarted')
for x in [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
          for nd in pi.nodes(pi.dump('pa5_eng'))]:
    if '运行' in x and len(x) < 40:
        tp.log('  引擎状态: %s' % x)
tp.log('done')
