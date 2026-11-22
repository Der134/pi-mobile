# -*- coding: utf-8 -*-
"""02 打开模型选择器 → dump → 找 claude-haiku-5-5 行读语义文本。只看不选。"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402


def main():
    tb.log('--- S2 model picker ---')
    tb.assert_foreground('s2-before')
    xml = tb.dump('02a_chat_before')
    hits = tb.find(xml, 'deepseek-flash', clickable=True)
    tb.log('CHIP_CANDIDATES=%d' % len(hits))
    chip = [n for n in hits if n.get('class') == 'android.widget.Button']
    if not chip:
        raise SystemExit('CHIP-NOT-FOUND')
    c = chip[0]
    tb.log('CHIP desc=%r box=%s' % (c.get('content-desc'), c['box']))
    tb.tap(c['cx'], c['cy'], wait=2.0)
    tb.assert_foreground('s2-after-open')
    img = tb.shot('02_picker_open')
    tb.log('PICKER_SHOT=%s nonwhite=%s' % (img.size, tb.nonwhite(img)))
    px = tb.dump('02b_picker')
    ns = tb.nodes(px)
    tb.log('PICKER_NODES=%d' % len(ns))
    with open(os.path.join(tb.SHOTS, '02b_picker_descs.txt'), 'w', encoding='utf-8') as f:
        for n in ns:
            d = n.get('content-desc') or ''
            t = n.get('text') or ''
            if d or t:
                f.write('class=%s desc=%r text=%r box=%s click=%s sel=%s\n'
                        % (n.get('class'), d, t, n['box'], n.get('clickable'), n.get('selected')))
    # 目标行
    target = tb.find(px, 'claude-haiku-5-5')
    tb.log('HAIKU_ROWS=%d' % len(target))
    for n in target:
        tb.log('  HAIKU class=%s desc=%r text=%r box=%s click=%s sel=%s'
               % (n.get('class'), n.get('content-desc'), n.get('text'), n['box'],
                  n.get('clickable'), n.get('selected')))
    newhits = tb.find(px, 'NEW')
    tb.log('NEW_NODES=%d' % len(newhits))
    for n in newhits:
        tb.log('  NEWNODE class=%s desc=%r text=%r box=%s' % (n.get('class'),
               n.get('content-desc'), n.get('text'), n['box']))
    # 也把 pi 1.1.0 分组与 opencode-go 段落列出
    for key in ('pi 1.1.0', 'opencode-go'):
        for n in tb.find(px, key):
            tb.log('  [%s] class=%s desc=%r' % (key, n.get('class'), n.get('content-desc')))


if __name__ == '__main__':
    main()
