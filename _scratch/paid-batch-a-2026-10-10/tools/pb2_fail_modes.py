# -*- coding: utf-8 -*-
"""PB2（批次 B）：真实 **429**（余额不足凭证）与真实 **中止**（长输出中途停止）的 App 侧归因。

预算：429 通常不计费；中止按已产出的 token 计费 ⇒ 合计 ≈$0.005 以内。
"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_CHAT = (95, 616)
RAIL_SESSIONS = (95, 463)
COMPOSER = (1735, 1970)
LAND = (3200, 2136)


def flat(tag):
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def pick_model(name):
    xml = pi.dump('pb2_chip')
    chip = None
    for nd in pi.clickables(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '·' in b and nd['box'][1] < 330 and 900 < nd['box'][0] < 1500:
            chip = nd
            break
    if chip is None:
        return 'no-chip'
    pi.tap(chip['cx'], chip['cy'], 2.0)
    for i in range(10):
        x2 = pi.dump('pb2_pick%d' % i)
        for nd in pi.clickables(x2):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return 'picked:%s' % b.strip()[:45]
        pi.swipe(1600, 1700, 1600, 700, 260, 0.8)
    return 'not-found'


def type_send(text, wait):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def stop_button():
    """聊天页的停止键（流式中出现）。"""
    for nd in pi.clickables(pi.dump('pb2_stop')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '停止' in b and nd['box'][1] > 1800:
            return nd
    return None


tp.log('=== PB2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != LAND:
    pi.rotate('landscape')
pi.tap(*RAIL_SESSIONS, 1.6)
for nd in pi.nodes(pi.dump('pb2_new')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', '')
    if '新建' in b and nd['box'][2] - nd['box'][0] < 700:
        pi.tap(nd['cx'], nd['cy'], 2.5)
        break
pi.tap(*RAIL_CHAT, 1.8)

# ── ① 真实 429（moonshotai-cn 余额不足/暂停）─────────────────────────
tp.log('切到 moonshotai-cn/kimi-k3 -> %s' % pick_model('kimi-k3'))
tp.log('  模型键: %s' % [x for x in flat('pb2_m1') if '·' in x][:1])
type_send('reply with exactly B429PROBE', wait=35.0)
ts = flat('pb2_429')
tp.log('① 429 路径文本：')
for x in ts:
    if any(k in x for k in ('429', '余额', '失败', '错误', '重试', 'Request', 'error', 'Error')):
        tp.log('   %s' % x[:130])
W.shot('pb2_01_429')

# ── ② 真实中止（长输出中途停）───────────────────────────────────────
tp.log('切回 deepseek/deepseek-flash -> %s' % pick_model('deepseek-flash'))
type_send('Write a very long 2000-word essay about the history of the Roman Empire. Output only the essay.',
          wait=12.0)
sb = stop_button()
tp.log('② 停止键 = %s' % (None if sb is None else sb['box']))
W.shot('pb2_02_streaming')
if sb is not None:
    pi.tap(sb['cx'], sb['cy'], 3.0)
    tp.log('   已点停止')
else:
    pi.sh('input', 'keyevent', '4')   # 兜底：Esc 类取消（部分平台无效果）
time.sleep(6.0)
ts2 = flat('pb2_abort')
tp.log('② 中止后文本：')
for x in ts2:
    if any(k in x for k in ('中止', '停止', '取消', '失败', 'abort', 'Abort', 'cancelled')):
        tp.log('   %s' % x[:130])
W.shot('pb2_03_aborted')
tp.log('done')


if __name__ == '__main__':
    pass
