# -*- coding: utf-8 -*-
"""PC2（批次 C）：codemode / tool_search 端到端（真实付费，≈$0.01）。

步骤：内置工具页开 codemode + tool_search → 重启引擎 → 新会话（deepseek-flash）
     → 提示模型用 codemode 跑脚本调 bash → 用 tool_search 找工具 → 还原开关 + 重启。
"""
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
COMPOSER = (1735, 1970)
COD = (1865, 728)          # codemode 开关（行主序第 5 行左）
TSEARCH = (2980, 728)      # tool_search 开关（第 5 行右）
COD_PROMPT = ('Use the codemode tool: write a script that calls the bash tool to run '
              '"echo CODEOK" and returns its output. Then reply with only that output.')
TS_PROMPT = 'Use the tool_search tool to find tools whose name or description contains "bash".'


def flat(tag):
    try:
        return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('  (dump %s 失败：%s)' % (tag, e))
        return []


def switches(tag='pc2_sw'):
    xml = pi.dump(tag)
    return sorted([nd for nd in pi.clickables(xml)
                   if nd['box'][0] > 1700 and nd['box'][2] - nd['box'][0] < 220
                   and nd['box'][3] - nd['box'][1] < 220], key=lambda n: n['box'][1])


def tools_page():
    pi.tap(95, 772, 1.8)                                  # rail 设置
    W.tap_label('内置工具', region=(100, 200, 1400, 2300), maxarea=900 * 220)
    time.sleep(1.0)


def restart_engine():
    pi.tap(95, 310, 1.8)
    ok, _ = W.tap_label('停止引擎', region=(1900, 200, 3200, 2136))
    time.sleep(4.0)
    ok2, _ = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
    time.sleep(10.0)
    return ok, ok2


def send(text, wait):
    pi.tap(95, 616, 1.6)
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def pick_model(name):
    for nd in pi.clickables(pi.dump('pc2_chip')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '·' in b and nd['box'][1] < 330 and 900 < nd['box'][0] < 1500:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            break
    for i in range(10):
        for nd in pi.clickables(pi.dump('pc2_pick%d' % i)):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return 'picked:%s' % b.strip()[:40]
        pi.swipe(1600, 1700, 1600, 700, 260, 0.8)
    return 'not-found'


tp.log('=== PC2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# ① 开两个扩展工具
tools_page()
sw = switches()
before = [nd.get('checked') for nd in sw]
for pt, name in ((COD, 'codemode'), (TSEARCH, 'tool_search')):
    pi.tap(*pt, 1.6)
    tp.log('开 %s -> %s' % (name, [nd.get('checked') for nd in switches('pc2_sw_%s' % name)]))
W.shot('pc2_00_tools_on')
tp.log('开关前=%s' % before)

# ② 重启引擎 → 新会话 → codemode
tp.log('重启引擎 -> %r' % (restart_engine(),))
pi.tap(95, 463, 1.6)
for nd in pi.nodes(pi.dump('pc2_new')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', '')
    if '新建' in b and nd['box'][2] - nd['box'][0] < 700:
        pi.tap(nd['cx'], nd['cy'], 2.5)
        break
pi.tap(95, 616, 1.8)
tp.log('模型 -> %s' % pick_model('deepseek-flash'))

send(COD_PROMPT, 45.0)
ts = flat('pc2_code')
tp.log('codemode 文本：')
for x in ts:
    if any(k in x for k in ('codemode', 'CODEOK', 'bash', '入参', '失败', '错误')):
        tp.log('   %s' % x[:130])
W.shot('pc2_01_codemode')

# ③ tool_search
send(TS_PROMPT, 35.0)
ts2 = flat('pc2_ts')
tp.log('tool_search 文本：')
for x in ts2:
    if any(k in x for k in ('tool_search', 'toolSearch', '找到', '搜索', 'bash', '失败', '错误')):
        tp.log('   %s' % x[:130])
W.shot('pc2_02_toolsearch')

# ④ 还原开关 + 重启
tools_page()
for pt, name in ((COD, 'codemode'), (TSEARCH, 'tool_search')):
    pi.tap(*pt, 1.6)
tp.log('还原后开关=%s' % [nd.get('checked') for nd in switches('pc2_sw_off')])
tp.log('重启引擎（还原）-> %r' % (restart_engine(),))
tp.log('done')
