# -*- coding: utf-8 -*-
"""把平板模型切到 opencode-go / deepseek-v4.1-flash（后续所有真机验证统一用它）。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

LOG = r'F:\workspace\pi-mobile\_scratch\pi-subagents-async-2026-10-11\model_switch.txt'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    pi.sh('am', 'force-stop', pi.PKG)
    time.sleep(2)
    pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(7)
    pi.awake_foreground()
    s0.goto_rail('聊天')
    x = pi.dump('m0')
    ts = s0.texts(x)
    log('当前模型 chip 候选 = %r' % ([t for t in ts if '·' in t and ('deepseek' in t or 'opencode' in t)][:3],))
    # 模型 chip：可点、文本含 ' · '（provider · model）
    chip = None
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if n.get('clickable') == 'true' and ' · ' in d and ('deepseek' in d or 'opencode' in d):
            chip = n
            break
    log('chip = %r' % ((chip['box'], (chip.get('content-desc') or chip.get('text'))[:60]) if chip else None,))
    if not chip:
        return
    pi.tap(chip['cx'], chip['cy'], wait=2.0)
    x1 = pi.dump('m1')
    ts1 = s0.texts(x1)
    log('选择器文本 = %r' % ([t[:60] for t in ts1[:24]],))
    # 找 opencode-go 提供商
    prov = None
    for n in pi.nodes(x1):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if 'opencode' in d and n.get('clickable') == 'true':
            prov = n
            break
    if prov:
        log('点 provider = %r' % ((prov.get('content-desc') or prov.get('text'))[:60],))
        pi.tap(prov['cx'], prov['cy'], wait=2.0)
        x2 = pi.dump('m2')
        log('provider 后文本 = %r' % ([t[:70] for t in s0.texts(x2)[:20]],))
        # 选 deepseek-v4.1-flash
        model = None
        for n in pi.nodes(x2):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if 'deepseek-v4.1-flash' in d:
                model = n
                break
        if model:
            log('点模型 = %r clickable=%s' % ((model.get('content-desc') or model.get('text'))[:60], model.get('clickable')))
            pi.tap(model['cx'], model['cy'], wait=2.5)
        else:
            log('未找到 deepseek-v4.1-flash 条目')
    else:
        log('选择器里没有 opencode 提供商条目')
    time.sleep(2)
    ts2 = texts('m3')
    log('切换后 chip = %r' % ([t for t in ts2 if ' · ' in t and ('deepseek' in t or 'opencode' in t)][:3],))
    log('== 模型切换结束 ==')


if __name__ == '__main__':
    main()
