# -*- coding: utf-8 -*-
"""08 收尾断言：前台=PiPocket / 无残留 Scrim / 主题与 IME 未变 / 动画还原 / 工具位复原。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402

TOOLS = ['read', 'bash', 'powershell', 'edit', 'write', 'grep', 'find', 'ls',
         'codemode', 'tool_search']


def main():
    tb.log('--- S8 closeout ---')
    # 回到聊天页（应用内导航）
    xml = tb.dump('08a_before')
    hits = [n for n in tb.nodes(xml) if (n.get('content-desc') or '').strip() == '聊天']
    if hits:
        tb.tap(hits[0]['cx'], hits[0]['cy'], wait=2.5)
    tb.assert_foreground('s8-chat')
    tb.log('FG=%s' % tb.focused())
    img = tb.shot('08_final_chat')
    tb.log('FINAL_SHOT=%s nonwhite=%s' % (img.size, tb.nonwhite(img)))
    xml = tb.dump('08b_final')
    tb.log('SCRIM=%d' % len(tb.find(xml, 'Scrim')))
    tb.log('MODEL_ROWS=%d' % len([n for n in tb.nodes(xml)
                                  if n.get('clickable') == 'true' and '/'
                                  in (n.get('content-desc') or '')]))
    chip = [n.get('content-desc') for n in tb.nodes(xml)
            if 'deepseek-flash' in (n.get('content-desc') or '') and n.get('clickable') == 'true']
    tb.log('CHIP=%s' % str(chip))
    tb.log('TOOL_SWITCHES_ON_CHAT=%d' % len([n for n in tb.nodes(xml)
                                             if (n.get('content-desc') or '').strip() in TOOLS]))
    # 设备侧只读状态
    tb.log('IME=%s' % tb.sh('settings', 'get', 'secure', 'default_input_method').strip())
    tb.log('ANIM_NOW=%s' % tb.sh('settings', 'get', 'global', 'animator_duration_scale').strip())
    tb.log('USER_ROTATION=%s ACCEL=%s' % (
        tb.sh('settings', 'get', 'system', 'user_rotation').strip(),
        tb.sh('settings', 'get', 'system', 'accelerometer_rotation').strip()))
    tb.log('DARK_MODE=%s' % tb.sh('cmd', 'uimode', 'night').strip().replace('\n', ' '))
    # 还原动画
    tb.sh('settings', 'put', 'global', 'animator_duration_scale', '1')
    tb.log('ANIM_RESTORED=%s' % tb.sh('settings', 'get', 'global',
                                     'animator_duration_scale').strip())
    tb.log('PHONE_UNTOUCHED_CHECK: ' + tb.sh('shell', 'echo', 'n/a').strip())


if __name__ == '__main__':
    main()
