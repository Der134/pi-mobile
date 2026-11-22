# -*- coding: utf-8 -*-
"""PA2（批次 A）：真实 **工具调用** E2E（纯 ASCII 提示词；`adb input text` 不支持 CJK，见 README 方法学）。

1 次真实调用（含 1 次 bash 工具轮）。判据：工具卡出现 + 输出含哨兵串 + 统计条「步」增加。
"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)
LAND = (3200, 2136)
SENT = 'PA2TOOLOK'


def ensure_landscape():
    pi.rotate('landscape')
    sz = pi.shot_size()
    if sz != LAND:
        tp.log('!! 方向断言失败：%s' % (sz,))
        return False
    return True


def type_send(text, wait=30.0):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def texts():
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump('pa2'))]


def stats():
    out = []
    for nd in pi.nodes(pi.dump('pa2_stats')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if ('轮' in b and '步' in b) or ('tok' in b and '缓存' in b):
            out.append(b.strip()[:130])
    return sorted(set(out))


def main():
    tp.log('=== PA2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    if not ensure_landscape():
        return
    pi.tap(*RAIL_CHAT, 1.6)
    tp.log('发送前统计: %s' % stats())

    type_send('Run this exact bash command and reply with only its output: echo %s' % SENT, wait=35.0)
    ts = texts()
    hit_sent = any(SENT in x for x in ts)
    hit_bash = any(x.startswith('bash') or '入参' in x for x in ts)
    tp.log('[工具轮] 命中哨兵 %s = %s ; 命中工具卡/入参 = %s' % (SENT, hit_sent, hit_bash))
    for x in ts:
        if SENT in x or '入参' in x or x.startswith('bash') or 'bash' in x[:6]:
            tp.log('   %s' % x[:120])
    W.shot('pa2_01_tool')
    st = stats()
    for s in st:
        tp.log('   统计: %s' % s)
    tp.log('done')


if __name__ == '__main__':
    main()
