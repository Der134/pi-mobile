# -*- coding: utf-8 -*-
"""平板（只读）：App 侧扩展面是否暴露 llama.cpp / 分类器 —— 引擎页扩展卡 + 设置→扩展与技能。

安全门：前台必须含 com.pipocket.pipoc。零写入、零模型调用。
输出：<OUT>/t_ext_page.txt + shots/ext_*.png
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\c2-2026-10-11'
pi.SHOTS = os.path.join(OUT, 'shots')
os.makedirs(pi.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_rail(label, wait=2.0):
    xml = pi.dump('ex_nav_%s' % label)
    for n in pi.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            pi.tap(n['cx'], n['cy'], wait)
            return True
    return False


def main():
    log('=== 平板扩展面只读 %s ===' % time.strftime('%H:%M:%S'))
    focus = pi.focused()
    log('前台 = %s' % focus)
    if 'com.pipocket.pipoc' not in focus:
        log('FAIL 安全门：前台非 PiPocket ⇒ 零输入退出')
        return
    # 引擎页：已加载扩展与技能卡
    tap_rail('引擎')
    xml = pi.dump('ex_engine')
    for n in pi.nodes(xml):
        blob = ((n.get('content-desc') or '') + (n.get('text') or '')).strip()
        if '已加载扩展与技能' in blob or '扩展 ×' in blob or '工具 ×' in blob:
            log('  引擎卡 = %r' % blob.replace('\n', ' | ')[:170])
    img = pi.shot('ext_engine.png')
    log('  shot=ext_engine.png')
    # 设置 → 扩展与技能
    tap_rail('设置')
    xml = pi.dump('ex_set')
    hit = None
    for i in range(12):
        for n in pi.nodes(xml):
            desc = (n.get('content-desc') or '')
            if n.get('clickable') == 'true' and (desc.startswith('扩展') or '扩展与技能' in desc):
                hit = n
                break
        if hit:
            break
        pi.swipe(1430, 2500, 1430, 1300, 400, 0.8)
        xml = pi.dump('ex_set%d' % (i + 1))
    if hit is None:
        log('FAIL: 未找到「扩展与技能」入口')
        for n in pi.nodes(xml):
            if n.get('clickable') == 'true':
                log('  可点: %s %r' % (n['box'], ((n.get('content-desc') or '') + (n.get('text') or ''))[:60]))
    else:
        log('  入口 box=%s desc=%r' % (hit['box'], (hit.get('content-desc') or '')[:60]))
        pi.tap(hit['cx'], hit['cy'], 2.2)
        xd = pi.dump('ex_ext')
        low = ('llama', 'codemode', 'tool-search', 'tool_search', 'mcp', '分类器', 'classifier', '扩展')
        for n in pi.nodes(xd):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if any(k in blob.lower() for k in low):
                log('  %s clk=%s %r' % (n['box'], n.get('clickable'), blob.replace('\n', ' | ')[:170]))
        img = pi.shot('ext_page.png')
        log('  shot=ext_page.png')
    log('终态前台 = %s' % pi.focused())
    with io.open(os.path.join(OUT, 't_ext_page.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
