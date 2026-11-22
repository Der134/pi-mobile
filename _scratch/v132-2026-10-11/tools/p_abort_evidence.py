# -*- coding: utf-8 -*-
"""手机：补证工具卡「已中止」真机路径（长任务 sleep 60 + 运行中诊断截图 + 盯停止键）。

上轮失败原因假设：运行中工具卡不在**可视语义树**（uiautomator 只 dump 可见节点）。
本轮加诊断：运行中截屏 + 必要时下滑，再判「卡片是否可见/是否只是视口问题」。
输出：<OUT>/p_abort_evidence.txt + shots_phone/abort_*.png
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v132-2026-10-11'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots_phone')
os.makedirs(ph.SHOTS, exist_ok=True)
LOG = []
ORIG_IME = 'com.sohu.inputmethod.sogouoem/.SogouIME'
EN_IME = 'com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def set_ime(ime):
    ph.sh('ime', 'set', ime)
    time.sleep(1.5)
    return ph.sh('settings', 'get', 'secure', 'default_input_method').strip()


def tap_nav(label, wait=2.0):
    xml = ph.dump('ab_nav_%s' % label)
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            ph.tap(n['cx'], n['cy'], wait)
            return True
    return False


def scan(xml):
    """工具卡匹配：**含 bash + 徽标关键字**（手机版 desc 不以 bash 开头，且用户气泡也含 bash ⇒ 双重判据 + 排除气泡）。"""
    run, abort, done, keys = [], [], [], []
    badges = ('运行中', '执行成功', '执行失败', '已中止')
    for n in ph.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        flat = blob.replace('\n', ' | ')
        is_card = 'bash' in blob and any(b in blob for b in badges) and 'tool to run' not in blob and not blob.startswith('Use')
        if is_card:
            if '运行中' in blob:
                run.append(flat[:150])
            if '已中止' in blob:
                abort.append(flat[:150])
            if '执行成功' in blob or '执行失败' in blob:
                done.append(flat[:150])
        if n.get('clickable') == 'true' and ('停止' in blob or '中止' in blob) and '已中止' not in blob:
            keys.append((n, flat[:40]))
    return run, abort, done, keys


def main():
    log('=== 手机补证 aborted（sleep 60）%s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门：前台非 PiPocket ⇒ 零输入退出')
        return
    try:
        log('IME 原始 = %s' % set_ime(EN_IME))
        tap_nav('聊天')
        xml = ph.dump('ab_chat')
        comp = next((n for n in ph.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
        if comp is None:
            log('FAIL: 未找到 composer')
            return
        ph.tap(comp['cx'], comp['cy'], 1.0)
        ph.sh('input', 'text', 'Use%sthe%sbash%stool%sto%srun:%ssleep%s60')
        time.sleep(1.0)
        d = ph.dump('ab_typed')
        for n in ph.nodes(d):
            blob = ((n.get('content-desc') or '') + (n.get('text') or '')).strip()
            if 'sleep' in blob and 'bash' in blob:
                log('输入框 = %r' % blob[:70])
        send = next((n for n in ph.nodes(d) if n.get('clickable') == 'true'
                     and '发送' in ((n.get('content-desc') or '') + (n.get('text') or ''))), None)
        if send is None:
            log('FAIL: 未找到发送键')
            return
        ph.tap(send['cx'], send['cy'], 1.0)
        log('已发送；观测「运行中的工具卡」出现后再停（含 2 次诊断截图）')
        stop_node = None
        t0 = time.time()
        diag = 0
        while time.time() - t0 < 55:
            el = time.time() - t0
            if el > 3:
                ph.swipe(720, 2300, 720, 1500, ms=250, wait=0.4)  # 滚到底：让最新卡片进视口
            xml = ph.dump('ab_poll')
            run, abort, done, keys = scan(xml)
            if run:
                log('t=%.1fs 【运行中工具卡】%r' % (el, run[:1]))
                if keys:
                    stop_node = keys[0][0]
                    log('t=%.1fs 命中停止键 = %r ⇒ 点击' % (el, keys[0][1]))
                break
            if el > 8 and diag == 0:
                diag = 1
                img = ph.shot('abort_run_diag1.png')
                hits = [((n.get('content-desc') or '') + (n.get('text') or '')).strip().replace('\n', ' | ')[:80]
                        for n in ph.nodes(xml)]
                log('t=%.1fs 诊断①截图 nonwhite=%.4f；节点=%d；bash 节点=%d；运行中=%d'
                    % (el, ph.nonwhite(img), len(hits), len([h for h in hits if h.startswith('bash')]),
                       len([h for h in hits if '运行中' in h])))
            if el > 22 and diag == 1:
                diag = 2
                img = ph.shot('abort_run_diag2.png')
                hits = [((n.get('content-desc') or '') + (n.get('text') or '')).strip().replace('\n', ' | ')[:80]
                        for n in ph.nodes(xml)]
                log('t=%.1fs 诊断②截图 nonwhite=%.4f；节点=%d；bash 节点=%d；运行中=%d'
                    % (el, ph.nonwhite(img), len(hits), len([h for h in hits if h.startswith('bash')]),
                       len([h for h in hits if '运行中' in h])))
            if done and not run:
                log('t=%.1fs 已见终态（工具已跑完，未能中途停）：%r' % (el, done[:1]))
            time.sleep(1.2)
        if stop_node is not None:
            ph.tap(stop_node['cx'], stop_node['cy'], 1.0)
            log('已点停止')
        else:
            log('[warn] 45s 内未见停止键（可能仍在跑）')
        # 抓「已中止」工具卡
        hit = None
        t1 = time.time()
        while time.time() - t1 < 40:
            xml = ph.dump('ab_after')
            run, abort, done, keys = scan(xml)
            if abort:
                hit = abort[0]
                log('t=%.1fs 工具卡已中止 = %r' % (time.time() - t1, hit))
                ph.shot('abort_toolcard_aborted.png')
                break
            time.sleep(1.2)
        log('工具卡「已中止」捕获 = %s' % bool(hit))
        img = ph.shot('abort_final.png')
        log('终态截图 abort_final.png nonwhite=%.4f' % ph.nonwhite(img))
        for n in ph.nodes(ph.dump('ab_final')):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if blob.startswith('bash') or '已中止' in blob:
                log('  终态节点 = %r' % blob.replace('\n', ' | ')[:150])
    finally:
        log('IME 还原 = %s' % set_ime(ORIG_IME))
        log('终态前台 = %s' % ph.focused())
        with io.open(os.path.join(OUT, 'p_abort_evidence.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')
        log('=== 结束 ===')


if __name__ == '__main__':
    main()
