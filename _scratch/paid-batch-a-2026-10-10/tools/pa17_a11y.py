# -*- coding: utf-8 -*-
"""PA17（A7 TalkBack 语义审计，只读零成本）：
对 4 个关键页面统计「可点节点里有多少没有文本/描述」+ 列出典型漏标控件 + 专项检查聊天输入框是否在语义树里。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa17.txt'
RAIL = {'引擎': (95, 310), '会话': (95, 463), '聊天': (95, 616), '设置': (95, 772)}


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def audit(screen):
    rows = dn('pa17_' + screen)
    click = [(nd, b) for nd, b in rows if nd is not None and nd.get('clickable') == 'true']
    labelled = [(nd, b) for nd, b in click if b]
    unlabelled = [(nd, b) for nd, b in click if not b]
    return click, labelled, unlabelled


L = []
L.append('=== PA17 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

total_c = total_u = 0
for name, (x, y) in RAIL.items():
    pi.tap(x, y, 1.8)
    time.sleep(0.6)
    click, labelled, unlabelled = audit(name)
    total_c += len(click)
    total_u += len(unlabelled)
    L.append('%s：可点节点 %d；有标签 %d；**无标签 %d**' % (name, len(click), len(labelled), len(unlabelled)))
    for nd, _ in unlabelled[:6]:
        L.append('     无标签 @%s size=%dx%d' % (list(nd['box']),
                                             nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]))
    W.shot('pa17_' + name.replace('设置', 'settings').replace('会话', 'sessions')
           .replace('引擎', 'engine').replace('聊天', 'chat'))

L.append('合计：可点 %d，无标签 %d（%.1f%%）' % (total_c, total_u, 100.0 * total_u / max(1, total_c)))

# 专项：聊天输入框（composer）是否在语义树里
pi.tap(*RAIL['聊天'], 1.8)
time.sleep(0.8)
rows = dn('pa17_composer')
hit = [b for nd, b in rows if nd is not None and (nd['box'][1] > 1850 and nd['box'][0] > 2000)]
L.append('聊天页：y>1850 且 x>2000 的节点 = %s（发送键若为空列表 ⇒ TalkBack 触不到）' % (hit[:4],))
edit = [b for nd, b in rows if 'EditText' in (nd.get('class') or '') or '输入消息' in b]
L.append('聊天页：编辑框/输入提示相关节点 = %s' % (edit[:3],))
box = pi.dump('pa17_xml')
L.append('原始 XML 里含 EditText = %s；含「输入消息」= %s' % ('EditText' in box, '输入消息' in box))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
