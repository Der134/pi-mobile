# -*- coding: utf-8 -*-
"""OP3：功能面回归（零成本，修正版）。

- 输入框不在 uiautomator 语义树里 ⇒ 用标定坐标 (1735,1970) 聚焦（实测有效）。
- 回执取证读 **content-desc + text**（Flutter 把文本放 desc）。
- **禁用 BACK**。
"""
import time

import tp
import pi
import w2_walkthrough as W

DL = '/sdcard/Download'
COMPOSER = (1735, 1970)


def type_send(text, wait=3.5):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def texts(n=14, minlen=2):
    xml = pi.dump('op3_text')
    out = []
    for nd in pi.nodes(xml):
        t = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if len(t) > minlen:
            out.append(t)
    return out[-n:]


def show(tag, lines):
    tp.log('--- %s ---' % tag)
    for t in lines:
        tp.log('   %s' % t[:120])


def main():
    tp.log('=== OP3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    pi.rotate('landscape')
    W.fresh_app()
    W.tap_label('聊天', maxarea=400 * 400)
    W.shot('op3_00_chat')

    type_send('/tree')
    W.shot('op3_01_tree_empty')
    show('tree 空会话', texts(12))

    type_send('/import %s/closeout_mcp.jsonl' % DL, wait=4.0)
    W.shot('op3_02_import_mcp')
    show('import MCP', texts(14))

    type_send('/tree')
    W.shot('op3_03_tree_after')
    show('tree 导入后', texts(10))

    type_send('/import %s/closeout_img.jsonl' % DL, wait=4.0)
    W.shot('op3_04_import_image')
    show('import IMG', texts(14))

    ok, box = W.tap_label('导出 HTML', region=(1900, 200, 3200, 2136))
    tp.log('导出 HTML -> %s %s' % (ok, box))
    time.sleep(2.0)
    W.shot('op3_05_export_html')
    show('export', texts(12))

    # 新建会话（按钮在 dump 里 clickable=false ⇒ 用其 bounds 中心点按）
    W.tap_label('会话', maxarea=400 * 400)
    xml = pi.dump('op3_sessions')
    hit = None
    for nd in pi.nodes(xml):
        blob = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', '')
        if '新建' in blob and nd['box'][2] - nd['box'][0] < 600:
            hit = nd
            break
    if hit:
        pi.tap(hit['cx'], hit['cy'], 2.5)
        tp.log('新建会话 -> tap %s' % (hit['box'],))
    else:
        tp.log('新建会话 -> 未定位')
    W.shot('op3_06_new_session')
    show('新建后聊天页', texts(10))
    tp.log('done')


if __name__ == '__main__':
    main()
