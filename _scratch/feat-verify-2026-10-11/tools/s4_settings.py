# -*- coding: utf-8 -*-
"""04 关闭选择器 → 设置页 → 内置工具：先枚举再拨（只读枚举，不动开关）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402


def nav(xml, desc):
    hits = [n for n in tb.nodes(xml) if (n.get('content-desc') or '').strip() == desc
            and n.get('clickable') == 'true']
    return hits[0] if hits else None


def main():
    tb.log('--- S4 settings / builtin tools ---')
    tb.assert_foreground('s4-before')
    px = tb.dump('04a_state')
    scrim = tb.find(px, 'Scrim', clickable=True)
    tb.log('SCRIM_PRESENT=%d' % len(scrim))
    if scrim:
        tb.tap(scrim[0]['cx'], 300, wait=2.0)
    tb.assert_foreground('s4-after-scrim')
    px = tb.dump('04b_chat')
    tb.log('SCRIM_AFTER=%d' % len(tb.find(px, 'Scrim')))

    g = nav(px, '设置')
    tb.log('SETTINGS_NAV=%s' % str(g['box'] if g else None))
    if not g:
        tb.log('NAV_NODES: ' + ' | '.join(sorted({(n.get('content-desc') or '')[:20]
                                                  for n in tb.nodes(px) if n.get('content-desc')})))
        raise SystemExit('SETTINGS-NAV-NOT-FOUND')
    tb.tap(g['cx'], g['cy'], wait=2.5)
    tb.assert_foreground('s4-settings')
    img = tb.shot('04_settings')
    tb.log('SETTINGS_NONWHITE=%s' % tb.nonwhite(img))
    sx = tb.dump('04c_settings')
    tb.log('SETTINGS_NODES=%d' % len(tb.nodes(sx)))
    with open(os.path.join(tb.SHOTS, '04c_settings_descs.txt'), 'w', encoding='utf-8') as f:
        for n in tb.nodes(sx):
            d = (n.get('content-desc') or '').strip()
            t = (n.get('text') or '').strip()
            if d or t:
                f.write('class=%s desc=%r text=%r box=%s click=%s checkable=%s checked=%s\n'
                        % (n.get('class'), d, t, n['box'], n.get('clickable'),
                           n.get('checkable'), n.get('checked')))
    # 找「内置工具」入口
    hit = tb.find(sx, '内置工具')
    tb.log('BUILTIN_ENTRY=%d' % len(hit))
    for n in hit:
        tb.log('  %r box=%s click=%s' % ((n.get('content-desc') or n.get('text')), n['box'],
                                         n.get('clickable')))
    if hit:
        t = hit[0]
        tb.tap(t['cx'], t['cy'], wait=2.5)
    tb.assert_foreground('s4-builtin')
    img = tb.shot('04_builtin_tools')
    tb.log('BUILTIN_NONWHITE=%s' % tb.nonwhite(img))
    bx = tb.dump('04d_builtin')
    tb.log('BUILTIN_NODES=%d' % len(tb.nodes(bx)))
    with open(os.path.join(tb.SHOTS, '04d_builtin_descs.txt'), 'w', encoding='utf-8') as f:
        for n in tb.nodes(bx):
            f.write('class=%s desc=%r text=%r box=%s click=%s checkable=%s checked=%s\n'
                    % (n.get('class'), (n.get('content-desc') or ''), (n.get('text') or ''),
                       n['box'], n.get('clickable'), n.get('checkable'), n.get('checked')))
    sw = tb.switches(bx)
    tb.log('SWITCHES=%d' % len(sw))
    for n in sw:
        tb.log('  SW class=%s desc=%r checked=%s box=%s' % (n.get('class'),
               (n.get('content-desc') or '')[:70], n.get('checked'), n['box']))
    grep = tb.find(bx, 'grep')
    tb.log('GREP_NODES=%d' % len(grep))
    for n in grep:
        tb.log('  GREP class=%s desc=%r text=%r checked=%s box=%s click=%s'
               % (n.get('class'), (n.get('content-desc') or '')[:80], n.get('text'),
                  n.get('checked'), n['box'], n.get('clickable')))


if __name__ == '__main__':
    main()
