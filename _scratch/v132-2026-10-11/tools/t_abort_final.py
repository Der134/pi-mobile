# -*- coding: utf-8 -*-
"""平板：① aborted 工具卡补证 + 运行期工具卡文案取证（sleep 60）。

判据升级：手机那次运行中看到 `bash … 0.0s ✓`（疑似「工具未结束却显示执行成功」）⇒ 本脚本逐次记录
**任何含 bash 的节点全文**（含徽标），再决定在哪一刻点停止。
输出：<OUT>/t_abort_final.txt + shots/ext_abort_*.png
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v132-2026-10-11'
pi.SHOTS = os.path.join(OUT, 'shots')
os.makedirs(pi.SHOTS, exist_ok=True)
LOG = []
ORIG_IME = 'com.iflytek.inputmethod.miui/.FlyIME'
EN_IME = 'com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def set_ime(ime):
    pi.sh('ime', 'set', ime)
    time.sleep(1.5)
    return pi.sh('settings', 'get', 'secure', 'default_input_method').strip()


def tap_rail(label, wait=2.0):
    xml = pi.dump('af_nav_%s' % label)
    for n in pi.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            pi.tap(n['cx'], n['cy'], wait)
            return True
    return False


def bash_nodes(xml):
    out = []
    for n in pi.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        flat = blob.replace('\n', ' | ')
        if 'bash' in blob and 'tool to run' not in blob and not flat.startswith('Use'):
            out.append((n, flat[:170]))
    return out


def stop_keys(xml):
    out = []
    for n in pi.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if ('停止' in blob or '中止' in blob) and '已中止' not in blob:
            out.append((n, blob.replace('\n', ' | ')[:40]))
    return out


def main():
    log('=== 平板 aborted 补证（sleep 60）%s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % pi.focused())
    if 'com.pipocket.pipoc' not in pi.focused():
        log('FAIL 安全门：前台非 PiPocket ⇒ 零输入退出')
        return
    try:
        log('IME = %s' % set_ime(EN_IME))
        tap_rail('聊天')
        xml = pi.dump('af_chat')
        comp = next((n for n in pi.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
        if comp is None:
            log('FAIL: 无 composer')
            return
        pi.tap(comp['cx'], comp['cy'], 1.0)
        pi.sh('input', 'text', 'Use%sthe%sbash%stool%sto%srun:%ssleep%s60')
        time.sleep(1.2)
        d = pi.dump('af_typed')
        send = next((n for n in pi.nodes(d) if n.get('clickable') == 'true'
                     and '发送' in ((n.get('content-desc') or '') + (n.get('text') or ''))), None)
        if send is None:
            log('FAIL: 无发送键')
            return
        pi.tap(send['cx'], send['cy'], 1.0)
        log('已发送，等「工具卡出现」= 工具调用已发出，再等 3s 点停止（窗口 90s）')
        t0 = time.time()
        card_at = None
        diag = 0
        while time.time() - t0 < 90:
            el = time.time() - t0
            if el > 3:
                pi.swipe(1430, 2400, 1430, 1600, 250, 0.4)
            xml = pi.dump('af_poll')
            cards = bash_nodes(xml)
            ks = stop_keys(xml)
            if cards:
                if card_at is None:
                    card_at = el
                    log('t=%.1fs 【工具卡首现】%r' % (el, cards[-1][1]))
                    img = pi.shot('ext_abort_card_first.png')
                    log('  首现截图 nonwhite=%.4f' % pi.nonwhite(img))
                else:
                    log('t=%.1fs 工具卡 = %r' % (el, cards[-1][1]))
                if el - card_at >= 3.0 and ks:
                    log('t=%.1fs 工具卡已存在 %.1fs ⇒ 点停止 %r' % (el, el - card_at, ks[0][1]))
                    pi.tap(ks[0][0]['cx'], ks[0][0]['cy'], 1.0)
                    break
            else:
                if el > 12 and diag == 0:
                    diag = 1
                    img = pi.shot('ext_abort_diag1.png')
                    log('t=%.1fs 诊断①（节点=%d，含 bash=0，停止键=%d）' % (el, len(pi.nodes(xml)), len(ks)))
                if el > 30 and diag == 1:
                    diag = 2
                    log('t=%.1fs 诊断②（节点=%d，含 bash=0，停止键=%d）' % (el, len(pi.nodes(xml)), len(ks)))
            time.sleep(1.1)
        if card_at is None:
            log('[warn] 90s 内工具卡未出现（模型没走 bash）')
        hit = None
        t1 = time.time()
        while time.time() - t1 < 40:
            xml = pi.dump('af_after')
            cards = bash_nodes(xml)
            for n, flat in cards:
                if '已中止' in flat:
                    hit = flat
                    log('t=%.1fs 工具卡已中止 = %r' % (time.time() - t1, flat))
                    pi.shot('ext_abort_toolcard.png')
                    break
            if hit:
                break
            time.sleep(1.2)
        log('工具卡「已中止」捕获 = %s' % bool(hit))
        for n, flat in bash_nodes(pi.dump('af_final')):
            log('  终态含 bash 节点 = %r' % flat)
        img = pi.shot('ext_abort_final.png')
        log('终态截图 nonwhite=%.4f' % pi.nonwhite(img))
    finally:
        log('IME 还原 = %s' % set_ime(ORIG_IME))
        log('终态前台 = %s' % pi.focused())
        with io.open(os.path.join(OUT, 't_abort_final.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')
        log('=== 结束 ===')


if __name__ == '__main__':
    main()
