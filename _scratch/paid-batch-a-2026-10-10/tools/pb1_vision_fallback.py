# -*- coding: utf-8 -*-
"""PB1：ISSUE-093 修复真机验证（v1.2.16）。

① 文本模型（deepseek-v4-pro，input:["text"]）+ 附图 ⇒ **必须弹「当前模型不支持图像输入」**（含一键切换）——零成本
② 点「取消」⇒ 不添加附件（零成本）
③ 再附图 ⇒ 点「切换到 …（支持图像）」⇒ 模型键变 flash + 附件芯片出现（零成本）
④ 发送纯 ASCII 提示词 ⇒ 回复含图内唯一串 PA3VISIONOK（**1 次真实视觉调用**，≈$0.001）
"""
import time

import tp
import pi
import w2_walkthrough as W

PLUS = (1000, 1944)
OK_BTN = (2152, 1838)
CANCEL_BTN = (1011, 305)
COMPOSER = (1735, 1970)
LAND = (3200, 2136)
SENT = 'PA3VISIONOK'
PROMPT = 'Transcribe all text in this image. Reply with only that text.'


def flat(tag):
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def chip_model():
    for nd in pi.clickables(pi.dump('pb1_chip')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if '·' in b and nd['box'][1] < 330 and 900 < nd['box'][0] < 1500:
            return b.strip()[:50]
    return '?'


def attach(name):
    """+ → 选择器里按文件名找 → 确定；返回是否附着成功（弹窗另行处理）。"""
    pi.tap(*PLUS, 3.0)
    for i in range(6):
        for nd in pi.nodes(pi.dump('pb1_find%d' % i)):
            b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
            if name in b:
                pi.tap(nd['cx'], nd['cy'], 1.6)
                pi.tap(*OK_BTN, 3.0)
                return True
        pi.swipe(1600, 1600, 1600, 800, 280, 1.0)
        time.sleep(0.8)
    pi.tap(*CANCEL_BTN, 1.5)
    return False


def main():
    tp.log('=== PB1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    pi.awake_foreground()
    W.fresh_app()
    if pi.shot_size() != LAND:
        pi.rotate('landscape')
    pi.tap(95, 616, 1.6)                     # rail 聊天
    # 新建会话（默认模型，通常 v4-pro）
    pi.tap(95, 463, 1.6)
    xml = pi.dump('pb1_new')
    for nd in pi.nodes(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', '')
        if '新建' in b and nd['box'][2] - nd['box'][0] < 700:
            pi.tap(nd['cx'], nd['cy'], 2.5)
            break
    pi.tap(95, 616, 1.8)
    tp.log('当前模型 = %s' % chip_model())

    # ① 附图 → 期望弹窗
    a = attach('pa3pic')
    tp.log('① 选择文件 = %s' % a)
    W.shot('pb1_01_dialog')
    ts = flat('pb1_dialog')
    has_dialog = any('不支持图像输入' in x for x in ts)
    has_switch = any(x.startswith('切换到') for x in ts)
    has_keep = any(x.startswith('仍然添加') for x in ts)
    tp.log('① 弹窗出现=%s 含一键切换=%s 含仍然添加=%s' % (has_dialog, has_switch, has_keep))
    for x in ts:
        if '不支持图像' in x or x.startswith('切换到') or x.startswith('仍然添加') or '看不到图' in x:
            tp.log('   ui: %s' % x[:110])
    # ② 取消
    okc, _ = W.tap_label('取消', region=(600, 200, 3200, 2136))
    time.sleep(1.5)
    tp.log('② 点取消 = %s；附件芯片=%s' % (
        okc, [x for x in flat('pb1_after_cancel') if 'pa3pic' in x][:2]))
    W.shot('pb1_02_cancelled')

    # ③ 再附图 → 一键切换
    b = attach('pa3pic')
    tp.log('③ 再次选择文件 = %s' % b)
    oks, box = W.tap_label('切换到', region=(600, 200, 3200, 2136))
    tp.log('③ 点「切换到 …」= %s %s' % (oks, box))
    time.sleep(2.5)
    tp.log('③ 切换后模型 = %s' % chip_model())
    chips = [x for x in flat('pb1_chips') if 'pa3pic' in x or '5KB' in x]
    tp.log('③ 附件芯片 = %s' % chips[:3])
    W.shot('pb1_03_switched')

    # ④ 真实视觉调用（唯一花费）
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(40.0)
    ts2 = flat('pb1_reply')
    tp.log('④ 回复含哨兵 %s = %s（1 次真实视觉调用）' % (SENT, any(SENT in x for x in ts2)))
    for x in ts2:
        if SENT in x or 'v1.2.15' in x.upper() or "can't" in x:
            tp.log('   %s' % x[:110])
    W.shot('pb1_04_reply')
    tp.log('done')


if __name__ == '__main__':
    main()
