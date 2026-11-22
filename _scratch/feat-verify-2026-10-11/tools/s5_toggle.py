# -*- coding: utf-8 -*-
"""05 内置工具：grep 开 → 复读 → 关回 → 复读（唯一写操作；前后全量枚举对比）。"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402

TOOLS = ['read', 'bash', 'powershell', 'edit', 'write', 'grep', 'find', 'ls',
         'codemode', 'tool_search']


def tool_states():
    """按 content-desc 精确匹配 10 个工具的 checked 状态（快照）。"""
    xml = tb.dump('05_tools_state')
    out = {}
    for n in tb.nodes(xml):
        d = (n.get('content-desc') or '').strip()
        if d in TOOLS and 'Switch' in (n.get('class') or ''):
            out[d] = (n.get('checked'), n['box'])
    return out


def snap(tag):
    s = tool_states()
    tb.log('[%s] states=%s' % (tag, {k: v[0] for k, v in sorted(s.items())}))
    return s


def tap_switch(name):
    s = tool_states()
    if name not in s:
        raise SystemExit('SWITCH-NOT-FOUND: ' + name)
    checked, box = s[name]
    tb.log('TAP %s pre_checked=%s box=%s' % (name, checked, box))
    tb.tap((box[0] + box[2]) // 2, (box[1] + box[3]) // 2, wait=2.5)
    return checked


def main():
    tb.log('--- S5 grep toggle ---')
    tb.assert_foreground('s5-before')
    img = tb.shot('05a_before')
    tb.log('BEFORE_SHOT nonwhite=%s' % tb.nonwhite(img))
    a = snap('A 原始')
    if a.get('grep', (None,))[0] != 'false':
        tb.log('WARN: grep 原始状态非 false -> %s' % str(a.get('grep')))

    pre = tap_switch('grep')
    tb.assert_foreground('s5-after-on')
    img = tb.shot('05b_grep_on')
    tb.log('ON_SHOT nonwhite=%s' % tb.nonwhite(img))
    b = snap('B grep 打开后')
    tb.log('ASSERT_ON: grep=%s (pre=%s) -> %s'
           % (b.get('grep', (None,))[0], pre,
              'PASS' if b.get('grep', (None,))[0] == 'true' else 'FAIL'))

    # 留出落盘时间（写 settings.json 是 async）
    time.sleep(2.0)

    pre2 = tap_switch('grep')
    tb.assert_foreground('s5-after-off')
    img = tb.shot('05c_grep_off')
    tb.log('OFF_SHOT nonwhite=%s' % tb.nonwhite(img))
    c = snap('C grep 关回后')
    tb.log('ASSERT_OFF: grep=%s (pre=%s) -> %s'
           % (c.get('grep', (None,))[0], pre2,
              'PASS' if c.get('grep', (None,))[0] == 'false' else 'FAIL'))

    diff = {k: (a.get(k), c.get(k)) for k in TOOLS if a.get(k) != c.get(k)}
    tb.log('RESTORE_DIFF=%s -> %s' % (str(diff), 'PASS(全等)' if not diff else 'FAIL'))
    tb.log('FULL_A=%s' % str({k: v[0] for k, v in sorted(a.items())}))
    tb.log('FULL_B=%s' % str({k: v[0] for k, v in sorted(b.items())}))
    tb.log('FULL_C=%s' % str({k: v[0] for k, v in sorted(c.items())}))


if __name__ == '__main__':
    main()
