# -*- coding: utf-8 -*-
"""PA3（批次 A）：真实 **视觉附件** 1 轮（deepseek-flash 支持 image）。

判据：附件芯片出现 + 模型回复含图内**唯一哨兵串** `PA3VISIONOK`（只存在于图内）。
"""
import time

import tp
import pi

PICKER_SEARCH = (1820, 425)      # MIUI 文件选择器「搜索」
PICKER_OK = (2152, 1838)         # 「确定」
LAND = (3200, 2136)
SENT = 'PA3VISIONOK'


def dump_clicks(tag):
    xml = pi.dump(tag)
    out = []
    for nd in pi.clickables(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        out.append((nd['box'], b[:60]))
    return out


def texts():
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump('pa3'))]


def main():
    tp.log('=== PA3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    # 选择器当前应仍开着（上一探针）；否则重新打开
    if 'fileexplorer' not in pi.focused():
        tp.log('选择器未开 → 重新点 +')
        pi.tap(1000, 1944, 3.0)
    tp.log('focus=%s' % pi.focused())
    # 搜索我们的图
    pi.tap(*PICKER_SEARCH, 1.5)
    pi.sh('input', 'text', 'pa3pic')
    time.sleep(2.0)
    for b, s in dump_clicks('pa3_search'):
        tp.log('   search-hit %s %r' % (b, s))
    # 点搜索结果（含 pa3pic）
    xml = pi.dump('pa3_search2')
    picked = False
    for nd in pi.nodes(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if 'pa3pic' in b:
            pi.tap(nd['cx'], nd['cy'], 1.5)
            tp.log('tap 结果 %s %r' % (nd['box'], b.strip()[:50]))
            picked = True
            break
    if not picked:
        tp.log('!! 搜索结果里没有 pa3pic（可能需要先滚动/换相册）')
    pi.tap(*PICKER_OK, 3.0)
    tp.log('focus after ok=%s' % pi.focused())
    tp.shot('pa3_01_attached')
    ts = texts()
    for x in ts:
        if 'pa3pic' in x or 'attached' in x or 'KB' in x:
            tp.log('   chip: %s' % x[:90])
    tp.log('附件芯片出现 = %s' % any('pa3pic' in x for x in ts))

    # 发送（纯 ASCII）
    pi.tap(1735, 1970, 1.2)
    pi.sh('input', 'text', 'Transcribe%sall%stext%sin%sthis%simage.%sReply%swith%sonly%sthat%stext.' % ('%s',) * 9)
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(35.0)
    W = texts()
    tp.log('回复含哨兵 %s = %s' % (SENT, any(SENT in x for x in W)))
    for x in W:
        if SENT in x or 'PA3' in x or 'image' in x.lower():
            tp.log('   %s' % x[:110])
    tp.shot('pa3_02_reply')
    tp.log('done')


if __name__ == '__main__':
    main()
