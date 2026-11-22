# -*- coding: utf-8 -*-
"""手机 A26 定案：高频 dump —— 运行期/停止后工具卡「名字+徽标」节点是否时有时无。

每个采样记录：t、节点数、卡片区节点全文（含 bash / 徽标关键字）、有无停止键。
输出：<OUT>/p_a26_probe.txt + shots_phone/a26_*.png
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
EN = 'com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME'
ORIG = 'com.sohu.inputmethod.sogouoem/.SogouIME'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def sample(tag, t):
    xml = ph.dump(tag)
    ns = ph.nodes(xml)
    cards, stops, allnodes = [], 0, []
    for n in ns:
        blob = ((n.get('content-desc') or '') + ' || ' + (n.get('text') or '')).strip()
        if blob and blob != '||':
            allnodes.append(blob.replace('\n', ' | ')[:90])
            if 'bash' in blob or '运行中' in blob or '执行成功' in blob or '已中止' in blob or '(no output)' in blob:
                cards.append(blob.replace('\n', ' | ')[:120])
        if n.get('clickable') == 'true' and ('停止' in blob or '中止' in blob) and '已中止' not in blob:
            stops += 1
    log('  t=%5.1fs nodes=%-3d 停止键=%d 卡片区=%r' % (t, len(ns), stops, cards[:3]))
    return xml, cards, stops


def main():
    log('=== A26 高频 dump 定案 %s ===' % time.strftime('%H:%M:%S'))
    ph.sh('am', 'force-stop', 'com.pipocket.pipoc')
    time.sleep(1.5)
    ph.sh('ime', 'set', EN)
    time.sleep(1.5)
    ph.sh('am', 'start', '-n', 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity')
    time.sleep(5.0)
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门')
        return
    xml = ph.dump('a26_chat')
    comp = next((n for n in ph.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
    ph.tap(comp['cx'], comp['cy'], 1.0)
    ph.sh('input', 'text', 'RUN%sbash%stool:%ssleep%s20')
    time.sleep(1.0)
    d = ph.dump('a26_typed')
    snd = next((n for n in ph.nodes(d) if n.get('clickable') == 'true'
                and '发送' in ((n.get('content-desc') or '') + (n.get('text') or ''))), None)
    ph.tap(snd['cx'], snd['cy'], 0.8)
    t0 = time.time()
    log('已发送 —— 运行期密集采样：')
    stopped = False
    i = 0
    while time.time() - t0 < 45:
        el = time.time() - t0
        xml, cards, stops = sample('a26_s%d' % i, el)
        i += 1
        if not stopped and el > 6 and stops:
            sk = None
            for n in ph.nodes(xml):
                if n.get('clickable') == 'true':
                    b = (n.get('content-desc') or '') + (n.get('text') or '')
                    if ('停止' in b or '中止' in b) and '已中止' not in b:
                        sk = n
                        break
            if sk:
                ph.shot('a26_running.png')
                log('  ⇒ t=%.1fs 点停止（运行期截图 a26_running.png）' % el)
                ph.tap(sk['cx'], sk['cy'], 0.8)
                stopped = True
                time.sleep(0.6)
                log('停止后密集采样：')
                continue
        if stopped and el > 40:
            break
        time.sleep(0.15)
    ph.shot('a26_final.png')
    log('终态前台 = %s' % ph.focused())
    ph.sh('ime', 'set', ORIG)
    time.sleep(1.0)
    log('IME 还原 = %s' % ph.sh('settings', 'get', 'secure', 'default_input_method').strip())
    with io.open(os.path.join(OUT, 'p_a26_probe.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
