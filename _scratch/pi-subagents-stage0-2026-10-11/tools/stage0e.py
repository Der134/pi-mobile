# -*- coding: utf-8 -*-
"""阶段 0-e：/uidemo2 写入态与清除态完整取证（引擎卡四行 + 通知 mark）。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

LOG = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\stage0e.txt'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def card_lines(tag):
    xml = pi.dump(tag)
    ts = s0.texts(xml)
    keys = ('标题：', '状态 ', '状态：', 'W1-line', 'uidemo2', 'K1-状态')
    return [t for t in ts if any(k in t for k in keys)], ts


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    pi.awake_foreground()

    log('IME enabled = %r' % (pi.sh('ime', 'list', '-s').strip().splitlines(),))
    log('default IME = %r' % (pi.sh('settings', 'get', 'secure', 'default_input_method').strip(),))

    # 聊天发 /uidemo2
    s0.goto_rail('聊天')
    xc = pi.dump('e_chat')
    comp = [n for n in pi.nodes(xc) if (n.get('class') or '').endswith('EditText')]
    if not comp:
        log('composer 未找到'); return
    pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
    pi.sh('input', 'text', '/uidemo2')
    time.sleep(0.5)
    pi.sh('input', 'keyevent', '66')
    time.sleep(6)                     # 夹具 4s 后写入 + 弹 confirm
    pi.sh('input', 'keyevent', '111')
    time.sleep(0.5)

    lines, ts = card_lines('e_dialog_card')
    log('对话框期：卡片命中行 = %r' % (lines[:6],))
    log('对话框期：是否有取消按钮 = %s' % bool(s0.find(pi.dump('e_dlg'), '取消', clickable=True)))
    s0.shot('19_card_dialog')

    # 点取消
    cancel = s0.find(pi.dump('e_dlg2'), '取消', clickable=True)
    if cancel:
        pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
    time.sleep(5)
    lines2, _ = card_lines('e_after_cancel')
    log('取消后：卡片命中行 = %r' % (lines2[:6],))
    s0.shot('20_card_after_cancel')
    log('== stage0e 结束 ==')


if __name__ == '__main__':
    main()
