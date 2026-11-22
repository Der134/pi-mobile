# -*- coding: utf-8 -*-
"""平板补验②：英文 IME 输入 sleep 20 → **盯停止键**一出现就点 → 抓「已中止」→ 还原 IME。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11\tools')
import th  # noqa: E402

th.OUT = r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11'
th.pi.SHOTS = os.path.join(th.OUT, 'shots')
os.makedirs(th.pi.SHOTS, exist_ok=True)
LOG = []
ORIG_IME = 'com.iflytek.inputmethod.miui/.FlyIME'
EN_IME = 'com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def set_ime(ime):
    th.pi.sh('ime', 'set', ime)
    time.sleep(1.5)
    return th.pi.sh('settings', 'get', 'secure', 'default_input_method').strip()


def tap_rail(label, wait=2.0):
    xml = th.pi.dump('a2_nav_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, wait)
            return True
    return False


def main():
    log('=== 补验 aborted（盯停止键）%s ===' % time.strftime('%H:%M:%S'))
    log('foreground = %s' % th.assert_fg('a2'))
    try:
        set_ime(EN_IME)
        tap_rail('聊天')
        xml = th.pi.dump('a2_chat')
        comp = None
        for n in th.nodes(xml):
            if 'EditText' in (n.get('class') or ''):
                comp = n
                break
        if comp is None:
            log('FAIL: 无输入框')
            return
        th.pi.tap(comp['cx'], comp['cy'], 1.0)
        th.pi.sh('input', 'text', 'Use%sthe%sbash%stool%sto%srun:%ssleep%s20')
        time.sleep(1.0)
        d = th.pi.dump('a2_typed')
        for n in th.nodes(d):
            blob = ((n.get('content-desc') or '') + (n.get('text') or '')).strip()
            if 'sleep' in blob and 'bash' in blob:
                log('  输入 = %r' % blob[:80])
        send = None
        for n in th.nodes(d):
            if n.get('clickable') == 'true' and '发送' in ((n.get('content-desc') or '') + (n.get('text') or '')):
                send = n
                break
        if send is None:
            log('FAIL: 无发送键')
            return
        th.pi.tap(send['cx'], send['cy'], 0.8)
        log('  已发送，0.7s 轮询停止键…')
        stopped_at = None
        t0 = time.time()
        while time.time() - t0 < 45:
            xml = th.pi.dump('a2_poll')
            stop = None
            for n in th.nodes(xml):
                if n.get('clickable') != 'true':
                    continue
                blob = (n.get('content-desc') or '') + (n.get('text') or '')
                if '停止' in blob or '中止' in blob:
                    stop = n
                    break
            if stop:
                log('  t=%.1fs 命中停止键 box=%s ⇒ 点击' % (time.time() - t0, stop['box']))
                th.pi.tap(stop['cx'], stop['cy'], 0.8)
                stopped_at = time.time() - t0
                break
            time.sleep(0.7)
        if stopped_at is None:
            log('  [warn] 45s 未命中停止键')
        # 抓「已中止」
        hit = None
        t1 = time.time()
        while time.time() - t1 < 45:
            xml = th.pi.dump('a2_after')
            for n in th.nodes(xml):
                blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
                if '已中止' in blob:
                    hit = blob.replace('\n', ' | ')
                    log('  t=%.1fs 已中止卡片 = %r' % (time.time() - t1, hit[:180]))
            if hit:
                th.pi.shot('aborted_auto2_02_aborted.png')
                break
            time.sleep(1.0)
        img = th.pi.shot('aborted_auto2_03_final.png')
        log('  final nonwhite=%.4f aborted_hit=%s stopped_at=%s'
            % (th.pi.nonwhite(img), bool(hit), stopped_at))
        log('  终态卡片文本：')
        for n in th.nodes(th.pi.dump('a2_final')):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if any(k in blob for k in ('已中止', '执行成功', '执行失败', '运行中', 'bash')):
                log('    %s %r' % (n['box'], blob.replace('\n', ' | ')[:180]))
    finally:
        log('  IME 还原 = %s' % set_ime(ORIG_IME))
        with io.open(os.path.join(th.OUT, 't_aborted_auto2.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')
        log('=== 结束 ===')


if __name__ == '__main__':
    main()
