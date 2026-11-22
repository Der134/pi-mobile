# -*- coding: utf-8 -*-
"""INFO1：读平板当前凭证配置（零成本，不调用模型）。"""
import time

import tp
import pi
import w2_walkthrough as W

tp.log('=== INFO1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
W.fresh_app()
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('供应商凭证', region=(100, 200, 1000, 2300), maxarea=900 * 220)
W.shot('info1_providers')
xml = pi.dump('info1_prov')
for nd in pi.nodes(xml):
    b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' | ').strip()
    if any(k in b for k in ('已配置', 'Key 已配置', 'Base URL', '未配置')):
        tp.log('  %s %s' % (nd['box'], b[:90]))
pi.rotate('landscape')
pi.restore_rotation()
tp.log('done')
