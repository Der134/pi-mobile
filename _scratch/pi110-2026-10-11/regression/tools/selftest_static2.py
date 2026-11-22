# -*- coding: utf-8 -*-
"""自测②（**不碰设备**）：用已有 dump 复核 run.py 的定位判据 —— 历史设置页/引擎页/聊天页。

重点：① 「内置工具」卡的定位方式（startswith + clickable）在真实 dump 上命中 1 个；
② 工具行 10 个开关（text=read/bash/... + checked）解析正确；③ 引擎页「资产已过期」判定只在可点行成立。
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402
import run  # noqa: E402

P = r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11\shots'
OUTF = os.path.join(rh.REG, 'tools', 'selftest2.txt')
LINES = []


def w(m):
    LINES.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def load(name):
    p = os.path.join(P, name)
    return io.open(p, encoding='utf-8', errors='ignore').read() if os.path.exists(p) else None


def t_tools():
    xml = load('tc_tools.xml')
    if xml is None:
        w('[skip] tc_tools.xml 不存在')
        return
    cand = [n for n in rh.find(xml, startswith='内置工具') if n.get('clickable') == 'true']
    w('[tools-card] 设置页命中「内置工具」可点卡 = %d（期望 1；核心=按 xf 合并节点取上层卡）' % len(cand))
    for n in cand:
        w('   box=%s desc=%r' % (n['box'], (n.get('content-desc') or '')[:40]))
    want = {'read': True, 'bash': True, 'powershell': True, 'edit': True, 'write': True,
            'grep': False, 'find': False, 'ls': False, 'codemode': False, 'tool_search': False}
    rows = {}
    for n in rh.nodes(xml):
        if n.get('clickable') != 'true' or (n.get('class') or '').split('.')[-1] != 'Switch':
            continue
        t = (n.get('content-desc') or '').strip()      # 工具开关行标签在 content-desc（text 为空）
        if t in want:
            rows[t] = n
    got = {k: (v.get('checked') == 'true') for k, v in rows.items()}
    w('[tools-rows] 解析到 %d 行: %s' % (len(rows), sorted(rows)))
    w('[tools-rows] 状态 = %s' % got)
    w('[tools-rows] 与期望一致 = %s（偏差 %s）' % (got == want, {k: got.get(k) for k in want if got.get(k) != want[k]}))


def t_engine():
    for f in ('es_engine.xml', 'ri_final.xml', 'ri_ready.xml'):
        xml = load(f)
        if xml is None:
            continue
        stale = [n for n in rh.nodes(xml) if '过期' in rh.blob(n)]
        stale_clk = [n for n in stale if n.get('clickable') == 'true']
        run_hit = [n for n in rh.nodes(xml) if '引擎运行中' in rh.blob(n)]
        ver = [rh.blob(n).replace('\n', ' | ')[:110] for n in rh.nodes(xml) if 'pi 版本' in rh.blob(n)]
        w('[engine:%s] 过期节点=%d（可点=%d）运行中=%d 版本卡=%s' % (
            f, len(stale), len(stale_clk), len(run_hit), ver[:1]))
        for n in stale:
            w('   过期行 clickable=%s %r' % (n.get('clickable'), rh.blob(n).replace('\n', ' | ')[:80]))


def t_chat():
    xml = load('tc_chat.xml') or load('nf_chat.xml')
    if xml is None:
        w('[skip] tc_chat.xml/nf_chat.xml 不存在')
        return
    rails = [n for n in rh.nodes(xml) if n.get('clickable') == 'true'
             and (n.get('content-desc') or '').strip() in ('聊天', '会话', '引擎', '设置')]
    comp = [n for n in rh.nodes(xml) if 'EditText' in (n.get('class') or '')]
    big = sum(1 for n in rh.nodes(xml) if len(rh.blob(n)) > 400)
    w('[chat] rail=%d EditText=%d 长内容节点=%d' % (len(rails), len(comp), big))
    acts = sorted({(n.get('content-desc') or '').strip() for n in rh.nodes(xml)
                   if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip()})
    w('[chat] 可点项 = %s' % acts[:14])


def main():
    w('=== 自测② 定位判据（历史 dump，不接设备）===')
    t_tools()
    t_engine()
    t_chat()
    with io.open(OUTF, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(LINES) + '\n')
    w('输出 = %s' % OUTF)


if __name__ == '__main__':
    main()
