# -*- coding: utf-8 -*-
"""OP2：功能面回归（零成本）—— /tree、/import（MCP 工具卡 + 图片）、导出 HTML、新建会话。

修正：① 新建会话按钮在 App 刚启动时是**禁用态**（fresh_app 后需等就绪）；② fixture 用 adb push 直推。
纪律：**禁用 BACK**。
"""
import time

import tp
import pi
import w2_walkthrough as W

DL = '/sdcard/Download'


def wait_enabled(label, tries=12, gap=2.0, maxarea=400 * 400):
    """轮询直到该标签可点（App 启动后部分按钮先禁用）。"""
    for i in range(tries):
        xml = pi.dump('op2_wait')
        nd = W.smallest_match(xml, label, maxarea=maxarea)
        if nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            return True, nd['box'], i
        time.sleep(gap)
    return False, None, tries


def type_send(text, wait=3.5):
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def focus_composer():
    xml = pi.dump('op2_composer')
    for nd in pi.clickables(xml):
        d = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', '')
        if '输入消息' in d:
            pi.tap(nd['cx'], nd['cy'], 1.0)
            return nd['box']
    return None


def last_texts(n=12):
    xml = pi.dump('op2_text')
    out = []
    for nd in pi.nodes(xml):
        t = (nd.get('text') or '').replace('&#10;', ' ').strip()
        if t and len(t) > 1:
            out.append(t)
    return out[-n:]


def main():
    tp.log('=== OP2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    pi.rotate('landscape')
    W.fresh_app()
    ok, box = W.tap_label('会话', maxarea=400 * 400)
    tp.log('rail 会话 -> %s %s' % (ok, box))
    ok, box, tries = wait_enabled('新建')
    tp.log('新建会话 -> %s %s (第 %d 轮)' % (ok, box, tries))
    W.tap_label('聊天', maxarea=400 * 400)
    focus_composer()
    W.shot('op2_00_new_session')

    type_send('/tree')
    W.shot('op2_01_tree_empty')
    for t in last_texts(10):
        tp.log('   [tree空] %s' % t[:100])

    focus_composer()
    type_send('/import %s/closeout_mcp.jsonl' % DL)
    W.shot('op2_02_import_mcp')
    for t in last_texts(12):
        tp.log('   [import MCP] %s' % t[:100])

    focus_composer()
    type_send('/tree')
    W.shot('op2_03_tree_after')

    focus_composer()
    type_send('/import %s/closeout_img.jsonl' % DL)
    W.shot('op2_04_import_image')
    for t in last_texts(12):
        tp.log('   [import IMG] %s' % t[:100])

    ok, box = W.tap_label('导出 HTML', region=(1900, 200, 3200, 2136))
    tp.log('导出 HTML -> %s %s' % (ok, box))
    time.sleep(2.0)
    W.shot('op2_05_export_html')
    for t in last_texts(10):
        tp.log('   [export] %s' % t[:110])
    tp.log('done')


if __name__ == '__main__':
    main()
