# -*- coding: utf-8 -*-
"""OP1：功能面回归（零成本）—— /tree、/import（MCP 工具卡 + 图片）、导出 HTML、新建会话。

纪律：**禁用 BACK**（设置页/子页按 BACK 会退出 App）。
"""
import time

import tp
import pi
import w2_walkthrough as W

DL = '/sdcard/Download'
FIX = {
    'closeout_mcp.jsonl': r'F:\workspace\pi-mobile\_scratch\a12-mcp-probe-2026-10-10\session_direct.jsonl',
    'closeout_img.jsonl': r'F:\workspace\pi-mobile\_scratch\f5-verify-2026-10-09\f5session.jsonl',
}


def type_send(text, wait=3.0):
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')          # Enter
    time.sleep(wait)


def tap_composer():
    """点聊天输入框（横屏内容列底部的 pill）。"""
    xml = pi.dump('op1_composer')
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '') + (nd.get('text') or '')
        if '输入消息' in d.replace('&#10;', ''):
            pi.tap(nd['cx'], nd['cy'], 1.0)
            return nd['box']
    return None


def chat_text():
    """取聊天页可见文本（回执取证）。"""
    xml = pi.dump('op1_text')
    out = []
    for nd in pi.nodes(xml):
        t = (nd.get('text') or '').replace('&#10;', ' ').strip()
        if t and len(t) > 1:
            out.append(t)
    return out


def main():
    tp.log('=== OP1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    pi.rotate('landscape')
    for name, src in FIX.items():
        pi.sh('push', src, '%s/%s' % (DL, name))
    tp.log('fixtures pushed: %s' % (pi.sh('ls', '-l', DL + '/closeout_mcp.jsonl', DL + '/closeout_img.jsonl').strip(),))
    W.fresh_app()

    # ① 新建会话
    W.tap_label('会话', maxarea=400 * 400)
    ok, box = W.tap_label('新建', maxarea=400 * 400)
    tp.log('新建会话 -> %s %s' % (ok, box))
    W.tap_label('聊天', maxarea=400 * 400)
    pi.tap(*[int(v) for v in (tap_composer() or (1600, 1900))])
    W.shot('op1_00_new_session')

    # ② /tree（空会话，只读）
    type_send('/tree')
    W.shot('op1_01_tree_empty')
    for t in chat_text()[-14:]:
        tp.log('   tree-text: %s' % t[:90])

    # ③ /import MCP 工具卡会话
    type_send('/import %s/closeout_mcp.jsonl' % DL)
    W.shot('op1_02_import_mcp')
    for t in chat_text()[-16:]:
        tp.log('   import-text: %s' % t[:90])

    # ④ /tree（导入后应有多条目）
    pi.tap(*[int(v) for v in (tap_composer() or (1600, 1900))])
    type_send('/tree')
    W.shot('op1_03_tree_after')

    # ⑤ /import 图片会话
    pi.tap(*[int(v) for v in (tap_composer() or (1600, 1900))])
    type_send('/import %s/closeout_img.jsonl' % DL)
    W.shot('op1_04_import_image')
    for t in chat_text()[-16:]:
        tp.log('   img-text: %s' % t[:90])

    # ⑥ 导出 HTML（引擎栏按钮）
    ok, box = W.tap_label('导出 HTML', region=(1900, 200, 3200, 2136))
    tp.log('导出 HTML -> %s %s' % (ok, box))
    W.shot('op1_05_export_html')
    time.sleep(1.5)
    for t in chat_text()[-10:]:
        tp.log('   export-text: %s' % t[:100])
    tp.log('done')


if __name__ == '__main__':
    main()
