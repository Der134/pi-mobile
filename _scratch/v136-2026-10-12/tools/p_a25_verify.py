# -*- coding: utf-8 -*-
"""手机：v1.3.6 复跑 A25 两条判据（执行期「运行中」卡 + 中止后「已中止」卡）。

输入：Gboard 英文模式 + 小写 `%s` 转义（大写 %S 会字面进入，已实测）。
输出：<OUT>/p_a25_verify.txt + shots_phone/a25p_*.png
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v136-2026-10-12'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots_phone')
os.makedirs(ph.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def cards(xml):
    out = []
    for n in ph.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        flat = blob.replace('\n', ' | ')
        if 'bash' in blob and 'tool to run' not in blob and 'BASH' not in flat:
            out.append(flat[:160])
    return out


def stop_key(xml):
    for n in ph.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if ('停止' in blob or '中止' in blob) and '已中止' not in blob:
            return n
    return None


def main():
    log('=== 手机 A25 复跑 %s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门：前台非 PiPocket ⇒ 零输入退出')
        return
    log('IME = %s' % ph.sh('settings', 'get', 'secure', 'default_input_method').strip())
    xml = ph.dump('pv_chat')
    comp = next((n for n in ph.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
    if comp is None:
        log('FAIL: 无 composer')
        return
    ph.tap(comp['cx'], comp['cy'], 1.0)
    # 清掉可能残留的草稿（上一轮探针留下的字面 %S 文本）
    ph.sh('input', 'keyevent', '123')
    ph.sh('shell', 'for i in $(seq 1 40); do input keyevent 67; done')
    time.sleep(0.6)
    ph.sh('input', 'text', 'RUN%sbash%stool:%ssleep%s20')
    time.sleep(1.2)
    d = ph.dump('pv_typed')
    snd = next((n for n in ph.nodes(d) if n.get('clickable') == 'true'
                and '发送' in ((n.get('content-desc') or '') + (n.get('text') or ''))), None)
    if snd is None:
        log('FAIL: 无发送键')
        return
    ph.tap(snd['cx'], snd['cy'], 1.0)
    log('已发送；等「运行中」卡（判据一）')
    t0 = time.time()
    run_at = None
    while time.time() - t0 < 50:
        el = time.time() - t0
        if el > 3:
            ph.swipe(720, 2300, 720, 1500, 250, 0.4)
        xml = ph.dump('pv_poll')
        cs = cards(xml)
        if cs:
            log('t=%.1fs 卡 = %r' % (el, cs[-1]))
        for flat in cs:
            if '运行中' in flat and run_at is None:
                run_at = el
                img = ph.shot('a25p_running_card.png')
                log('t=%.1fs 【运行中卡】%r ⇒ 截图（nonwhite=%.4f）' % (el, flat, ph.nonwhite(img)))
        if run_at is not None and el - run_at >= 2.5:
            sk = stop_key(xml)
            if sk is not None:
                log('t=%.1fs 执行中点停止' % el)
                ph.tap(sk['cx'], sk['cy'], 1.0)
                break
        time.sleep(1.0)
    log('判据一（运行中卡）= %s' % ('PASS' if run_at is not None else 'FAIL/UNKNOWN'))
    hit = None
    t1 = time.time()
    while time.time() - t1 < 40:
        xml = ph.dump('pv_after')
        for flat in cards(xml):
            if '已中止' in flat:
                hit = flat
                img = ph.shot('a25p_aborted_card.png')
                log('t=%.1fs 【已中止卡】%r ⇒ 截图（nonwhite=%.4f）' % (time.time() - t1, flat, ph.nonwhite(img)))
                break
        if hit:
            break
        time.sleep(1.0)
    log('判据二（已中止卡）= %s' % ('PASS' if hit else 'FAIL/UNKNOWN'))
    for flat in cards(ph.dump('pv_final')):
        log('  终态卡 = %r' % flat)
    log('终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 'p_a25_verify.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
