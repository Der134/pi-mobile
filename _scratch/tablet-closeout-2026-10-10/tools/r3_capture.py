# -*- coding: utf-8 -*-
"""R3：强制横屏后重抓 19/20/21(亮)/22(暗) 的 4pane，并逐个反查主题名。"""
import time

import tp
import pi
import r2_themes as R


def verify_name():
    pi.tap(95, 772, 1.8)                       # 横屏 rail 设置
    xml = pi.dump('r3_verify')
    got = ''
    for node in pi.nodes(xml):
        d = R.norm(node.get('content-desc')) + R.norm(node.get('text'))
        if 'App 主题' in d:
            got = d.strip()
            break
    pi.sh('input', 'keyevent', '4')
    time.sleep(1.2)
    return got


def main():
    tp.log('=== R3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    tp.log('shot_size(forced landscape)=%s' % (pi.rotate('landscape'),))
    for n, dark in ((19, None), (20, None), (22, True), (21, False)):
        ok, why = R.select(n, dark)
        tp.log('select %02d dark=%s -> %s (%s)' % (n, dark, ok, why))
        if not ok:
            continue
        nm = verify_name()
        tp.log('  verify: %r' % nm[:80])
        R.rail('聊天')
        img, p = tp.shot('L%02d_%s_4pane' % (n, 'dark' if dark else ('light' if dark is False else 'fixed')))
        tp.log('  shot=%s size=%s nonwhite=%s' % (p, img.size, pi.nonwhite(img)))
    tp.log('rotation restored: %s' % (pi.restore_rotation(),))


main()
