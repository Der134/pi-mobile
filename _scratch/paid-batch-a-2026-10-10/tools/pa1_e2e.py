# -*- coding: utf-8 -*-
"""PA1（批次 A / 真实付费调用）：连通性 + 真实 E2E（App 发起 → 真模型 → 真 bash 工具 → 渲染）。

花费口径：本脚本最多 3 次真实调用（每次 prompt < 60 token，输出 < 200 token）。
纪律：新建会话做花名册归集；每步截图 + dump；**禁用 BACK**；每阶段断言方向。
"""
import re
import time

import tp
import pi
import w2_walkthrough as W

RAIL_CHAT = (95, 616)
RAIL_SESSIONS = (95, 463)
COMPOSER = (1735, 1970)
LAND = (3200, 2136)
MODEL = 'deepseek-flash'


def ensure_landscape():
    pi.rotate('landscape')
    sz = pi.shot_size()
    if sz != LAND:
        tp.log('!! 方向断言失败：%s' % (sz,))
        return False
    return True


def type_send(text, wait=6.0):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def texts():
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump('pa1'))]


def stats():
    xml = pi.dump('pa1_stats')
    out = []
    for nd in pi.nodes(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '轮' in b and '步' in b:
            out.append(b.strip()[:120])
        if 'tok' in b and '缓存' in b:
            out.append(b.strip()[:120])
    return out


def pick_model(name):
    """点模型键 → 选择器里选模型（dump 驱动）。"""
    xml = pi.dump('pa1_chip')
    chip = None
    for nd in pi.clickables(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '·' in b and nd['box'][1] < 330 and 900 < nd['box'][0] < 1500:
            chip = nd
            break
    if chip is None:
        return 'no-chip'
    tp.log('模型键 -> %s %r' % (chip['box'], ((chip.get('content-desc') or '')).replace('&#10;', ' ')[:40]))
    pi.tap(chip['cx'], chip['cy'], 2.0)
    for i in range(6):
        x2 = pi.dump('pa1_pick%d' % i)
        for nd in pi.clickables(x2):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return 'picked:%s' % b.strip()[:50]
        pi.swipe(1600, 1600, 1600, 700, 260, 0.8)   # 列表下滚
    return 'not-found'


def main():
    tp.log('=== PA1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    W.fresh_app()
    if not ensure_landscape():
        return

    # 新建会话（花费归集）
    pi.tap(*RAIL_SESSIONS, 1.8)
    xml = pi.dump('pa1_new')
    hit = None
    for nd in pi.nodes(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', '')
        if '新建' in b and nd['box'][2] - nd['box'][0] < 700:
            hit = nd
            break
    tp.log('新建会话 -> %s' % (hit['box'] if hit else None,))
    if hit:
        pi.tap(hit['cx'], hit['cy'], 2.5)
    pi.tap(*RAIL_CHAT, 1.8)

    st = pick_model(MODEL)
    tp.log('选模型 %s -> %s' % (MODEL, st))
    W.shot('pa1_00_model')

    # ① 真实对话（1 次调用）
    type_send('reply with exactly PA1OK', wait=12.0)
    t1 = texts()
    tp.log('[① 对话] 命中 PA1OK = %s' % any('PA1OK' in x for x in t1))
    for x in t1:
        if 'PA1OK' in x:
            tp.log('   %s' % x[:100]); break
    W.shot('pa1_01_chat')
    for s in stats():
        tp.log('   统计: %s' % s)

    # ② 真实工具调用（1 次调用，含工具轮）
    type_send('Use the bash tool to run: echo PA1TOOLOK  然后只回复该输出', wait=25.0)
    t2 = texts()
    tp.log('[② 工具] 命中 PA1TOOLOK = %s | 工具卡 = %s' % (
        any('PA1TOOLOK' in x for x in t2), any('bash' in x for x in t2)))
    for x in t2:
        if 'PA1TOOLOK' in x or 'bash' in x or '入参' in x:
            tp.log('   %s' % x[:110])
    W.shot('pa1_02_tool')
    for s in stats():
        tp.log('   统计: %s' % s)
    tp.log('done')


if __name__ == '__main__':
    main()
