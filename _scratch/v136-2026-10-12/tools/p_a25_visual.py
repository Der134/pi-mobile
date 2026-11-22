# -*- coding: utf-8 -*-
"""手机：A25 视觉复跑（截图判据）—— 主题 02 的卡片不暴露工具名/徽标到语义树，只能用图判。

先 force-stop 清掉输入框残留草稿。输出：<OUT>/p_a25_visual.txt + shots_phone/a25v_*.png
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
PKG = 'com.pipocket.pipoc'
ACT = 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def stop_key(xml):
    for n in ph.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if ('停止' in blob or '中止' in blob) and '已中止' not in blob:
            return n
    return None


def main():
    log('=== 手机 A25 视觉复跑 %s ===' % time.strftime('%H:%M:%S'))
    ph.sh('am', 'force-stop', PKG)
    time.sleep(1.5)
    ph.sh('am', 'start', '-n', ACT)
    time.sleep(5.0)
    log('前台 = %s' % ph.focused())
    if PKG not in ph.focused():
        log('FAIL 安全门')
        return
    log('IME = %s' % ph.sh('settings', 'get', 'secure', 'default_input_method').strip())
    xml = ph.dump('v_chat')
    comp = next((n for n in ph.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
    if comp is None:
        log('FAIL: 无 composer')
        return
    ph.tap(comp['cx'], comp['cy'], 1.0)
    ph.sh('input', 'text', 'RUN%sbash%stool:%ssleep%s20')
    time.sleep(1.2)
    d = ph.dump('v_typed')
    snd = next((n for n in ph.nodes(d) if n.get('clickable') == 'true'
                and '发送' in ((n.get('content-desc') or '') + (n.get('text') or ''))), None)
    if snd is None:
        log('FAIL: 无发送键')
        return
    ph.tap(snd['cx'], snd['cy'], 1.0)
    log('已发送；等 5s 后截「运行中」图（判据一：图判）')
    time.sleep(5.0)
    img = ph.shot('a25v_running.png')
    log('  运行中截图 a25v_running.png（nonwhite=%.4f）' % ph.nonwhite(img))
    # 找停止键并点
    xml = ph.dump('v_stop')
    sk = stop_key(xml)
    if sk is None:
        log('  [warn] 未找到停止键，再等 3s 重试')
        time.sleep(3.0)
        xml = ph.dump('v_stop2')
        sk = stop_key(xml)
    if sk is not None:
        log('  点停止 box=%s' % (sk['box'],))
        ph.tap(sk['cx'], sk['cy'], 1.0)
    else:
        log('  [warn] 仍未见停止键（可能已跑完）')
    time.sleep(4.0)
    img2 = ph.shot('a25v_aborted.png')
    log('  停止后截图 a25v_aborted.png（nonwhite=%.4f）' % ph.nonwhite(img2))
    log('  语义树节点（供对照）：')
    for n in ph.nodes(ph.dump('v_final')):
        blob = ((n.get('content-desc') or '') + ' || ' + (n.get('text') or '')).strip()
        if blob and blob != '||':
            log('    %s %r' % (n['box'], blob[:110]))
    log('终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 'p_a25_visual.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
