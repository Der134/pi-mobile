# -*- coding: utf-8 -*-
"""06 引擎页：找「导出诊断包」按钮（只扫描，不点）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402


def main():
    tb.log('--- S6 engine page scan ---')
    tb.assert_foreground('s6-before')
    xml = tb.dump('06a_cur')
    navs = [(n.get('content-desc') or '').strip() for n in tb.nodes(xml)
            if n.get('clickable') == 'true']
    tb.log('CUR_NAV=%s' % str(sorted(set(x[:16] for x in navs))))
    hit = [n for n in tb.nodes(xml) if (n.get('content-desc') or '').strip() == '引擎']
    if not hit:
        raise SystemExit('ENGINE-NAV-NOT-FOUND')
    tb.tap(hit[0]['cx'], hit[0]['cy'], wait=2.5)
    tb.assert_foreground('s6-engine')
    img = tb.shot('06_engine_top')
    tb.log('ENGINE_NONWHITE=%s' % tb.nonwhite(img))
    found = None
    for i in range(8):
        xml = tb.dump('06_engine_%02d' % i)
        hits = [n for n in tb.nodes(xml) if '导出诊断包' in (n.get('content-desc') or '')]
        descs = sorted({(n.get('content-desc') or '').strip()[:24] for n in tb.nodes(xml)
                        if n.get('clickable') == 'true'})
        tb.log('SCROLL %d clickables=%s' % (i, str(descs)))
        if hits:
            found = hits[0]
            break
        tb.swipe(1068, 2800, 1068, 1400, ms=400, wait=1.0)
    if not found:
        tb.shot('06_engine_scrolled')
        raise SystemExit('EXPORT-BTN-NOT-FOUND')
    tb.log('EXPORT_BTN desc=%r box=%s' % (found.get('content-desc'), found['box']))
    with open(os.path.join(tb.SHOTS, '06_export_btn.txt'), 'w', encoding='utf-8') as f:
        f.write('%r %s\n' % (found.get('content-desc'), found['box']))


if __name__ == '__main__':
    main()
