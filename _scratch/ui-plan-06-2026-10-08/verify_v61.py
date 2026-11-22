# -*- coding: utf-8 -*-
"""v1.1.61 真机复验：① 工具卡展开输出在彩色 codeBg 上的可读性（亮度自适应）
② 引擎页日志块 ③ 按钮危险色位置。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi      # noqa: E402

TAG = '06-flat/r2fix2'


def rail_tap(label, wait=1.6):
    xml = pi.dump('rail_v61')
    for n in pi.clickables(xml):
        d = (n.get('content-desc') or '').strip()
        w, h = n['box'][2] - n['box'][0], n['box'][3] - n['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(n['cx'], n['cy'], wait)
            return True
    print('!! rail', label)
    return False


pi.sh('am', 'start', '-n', 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity')
import time                                                # noqa: E402
time.sleep(7)
pi.awake_foreground()
pi.rotate('landscape')
pi.tap(1600, 1200, 1.5)          # 收键盘/取消搜索焦点
rail_tap('聊天')
img = pi.shot('v61_01_chat.png', tag=TAG)
print('chat', img.size, 'nonwhite=%.4f' % pi.nonwhite(img))
# 打开第一个含工具调用的会话
xml = pi.dump('v61_sessions')
cands = [n for n in pi.clickables(xml)
         if 30 <= n['cx'] <= 700 and 350 <= n['cy'] <= 2000 and (n['box'][2] - n['box'][0]) > 300]
print('会话卡:', [(n['box'], (n.get('content-desc') or '')[:40]) for n in cands[:3]])
if cands:
    pi.tap(cands[0]['cx'], cands[0]['cy'], 4.0)
img = pi.shot('v61_02_session.png', tag=TAG)
print('session', img.size, 'nonwhite=%.4f' % pi.nonwhite(img))
