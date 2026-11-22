# -*- coding: utf-8 -*-
"""01 启动 + 前台/尺寸断言 + 落地页 dump（只读导航）。"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402


def main():
    tb.log('--- S1 launch ---')
    # 临时关闭动画，提升 uiautomator 稳定性（收尾还原）
    tb.log('ANIM_BEFORE: ' + tb.sh('settings', 'get', 'global', 'animator_duration_scale').strip())
    tb.sh('settings', 'put', 'global', 'animator_duration_scale', '0')

    ok = tb.wake_launch(allow_launch=True)
    tb.log('LAUNCH_OK=%s' % ok)
    f = tb.assert_foreground('s1-launch')
    tb.log('FOREGROUND: ' + f)
    img = tb.shot('01_launch')
    tb.log('SHOT_SIZE: %s' % (img.size,))
    tb.log('NONWHITE: %s' % tb.nonwhite(img))
    xml = tb.dump('01_launch')
    tb.log('NODES=%d' % len(tb.nodes(xml)))
    # 打印全部含文本/描述的节点（缩略），便于定位导航
    for n in tb.nodes(xml):
        t = (n.get('text') or '').strip()
        d = (n.get('content-desc') or '').strip()
        if t or d:
            tb.log('  [%s] text=%r desc=%r box=%s click=%s sel=%s'
                   % (n.get('class', '')[-28:], t[:60], d[:60], n['box'],
                      n.get('clickable'), n.get('selected')))


if __name__ == '__main__':
    main()
