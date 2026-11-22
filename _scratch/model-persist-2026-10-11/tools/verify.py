# -*- coding: utf-8 -*-
"""模型固化验证（v1.2.49）：选 deepseek/deepseek-flash（写入 settings.json）→ 强制停止 App → 重启 → 芯片应仍是 flash。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\model-persist-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)
LOG = os.path.join(OUT, 'verify.txt')
WANT = 'deepseek/deepseek-flash'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_mp.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_mp.png', p)
    pi.sh('rm', '/sdcard/_mp.png')


def nodes(tag):
    for _ in range(3):
        try:
            return pi.nodes(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def chip_text(ns):
    for n in ns:
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if ' · ' in d and any(k in d for k in ('deepseek', 'opencode', 'minimax', 'moonshot')):
            return d.strip()[:60]
    return None


def boot(tag):
    pi.sh('am', 'force-stop', pi.PKG)
    time.sleep(2)
    pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(7)
    pi.awake_foreground()
    s0.goto_rail('聊天')
    # 等引擎起来
    for _ in range(20):
        ts = texts(tag + '_boot')
        if any('引擎已就绪' in t for t in ts) or any(' · ' in t and 'deepseek' in t for t in ts):
            break
        time.sleep(3)


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        boot('a')
        ns = nodes('a_chip')
        log('步骤1 当前芯片 = %r' % chip_text(ns))
        # 选模型
        chip = None
        for n in ns:
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if n.get('clickable') == 'true' and ' · ' in d and any(
                    k in d for k in ('deepseek', 'opencode', 'minimax', 'moonshot')):
                chip = n
                break
        if not chip:
            log('芯片未找到'); return
        pi.tap(chip['cx'], chip['cy'], wait=2.0)
        tgt = None
        for n in nodes('a_list'):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if d.startswith(WANT):
                tgt = n
                break
        log('列表目标 = %r' % (bool(tgt),))
        if not tgt:
            return
        pi.tap(tgt['cx'], tgt['cy'], wait=3.0)
        ts = texts('a_after')
        log('步骤2 切换后芯片 = %r' % ([t for t in ts if ' · ' in t and 'deepseek' in t][:2],))
        log('步骤2 提示 = %r' % ([t for t in ts if '默认模型' in t][:2],))
        shot('210_after_pick')

        # 强制停止 → 重启（引擎随 App 一起重启）
        boot('b')
        ts2 = texts('b_after')
        boot_line = [t for t in ts2 if '引擎已就绪' in t]
        chip2 = chip_text(nodes('b_chip'))
        log('步骤3 重启后芯片 = %r' % chip2)
        log('步骤3 引擎行 = %r' % ([t[:60] for t in boot_line[:1]],))
        shot('211_after_restart')
        ok = bool(chip2) and 'deepseek-flash' in chip2
        log('=== 固化结果 = %s ===' % ('PASS' if ok else 'FAIL'))
    finally:
        pass
    log('== 结束 ==')


if __name__ == '__main__':
    main()
