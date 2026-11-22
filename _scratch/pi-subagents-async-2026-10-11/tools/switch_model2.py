# -*- coding: utf-8 -*-
"""切换平板模型：opencode-go / deepseek-v4-flash（deepseek 家族的 flash，走 opencode 提供商）。"""
import io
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
    if not s0.find(pi.dump('n0'), '聊天', clickable=True):
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
    s0.goto_rail('聊天')
    x = pi.dump('n1')
    chip = None
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if n.get('clickable') == 'true' and ' · ' in d and ('deepseek' in d or 'opencode' in d or 'minimax' in d):
            chip = n
            break
    log('当前 chip = %r' % ((chip.get('content-desc') or chip.get('text'))[:50] if chip else None,))
    if not chip:
        return
    pi.tap(chip['cx'], chip['cy'], wait=2.0)
    x2 = pi.dump('n2')
    target = None
    for n in pi.nodes(x2):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if d.startswith('opencode-go/deepseek-v4-flash'):
            target = n
            break
    log('目标条目 = %r' % ((target.get('content-desc') or target.get('text'))[:60] if target else None,))
    if target:
        pi.tap(target['cx'], target['cy'], wait=2.5)
    time.sleep(2)
    ts = texts('n3')
    log('切换后 chip = %r' % ([t for t in ts if ' · ' in t and any(k in t for k in ('deepseek', 'opencode', 'minimax'))][:3],))
    log('引擎提示行 = %r' % ([t for t in ts if '引擎已就绪' in t][:1],))
    log('== 结束 ==')


if __name__ == '__main__':
    main()
