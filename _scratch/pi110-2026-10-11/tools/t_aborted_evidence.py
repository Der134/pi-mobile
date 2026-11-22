# -*- coding: utf-8 -*-
"""平板：等待用户手打「用 bash 执行 sleep 12」并点停止 ⇒ 抓 aborted + durationMs 真机证据。

采集：先点一次聊天页清场，然后 90s 内高频 dump（200ms 间隔）+ 关键帧截图。
输出：<OUT>/t_aborted_evidence.txt + shots/aborted_*.png
"""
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


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_rail(label, wait=2.0):
    xml = th.pi.dump('av_nav_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, wait)
            return True
    return False


def scan(xml):
    """返回 (运行中卡片, 已中止卡片, 成功/失败卡片) 的文本清单。"""
    running, aborted, done = [], [], []
    for n in th.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip().replace('\n', ' | ')
        if 'bash' not in blob and 'sleep' not in blob:
            continue
        if '运行中' in blob:
            running.append(blob[:200])
        if '已中止' in blob:
            aborted.append(blob[:200])
        if '执行成功' in blob or '执行失败' in blob:
            done.append(blob[:200])
    return running, aborted, done


def main():
    log('=== 等待用户手打「用 bash 执行 sleep 12」+ 点停止 %s ===' % time.strftime('%H:%M:%S'))
    log('foreground = %s' % th.assert_fg('aborted-evidence'))
    tap_rail('聊天')
    shot_running = shot_aborted = False
    t0 = time.time()
    while time.time() - t0 < 150:
        xml = th.pi.dump('av_t')
        running, aborted, done = scan(xml)
        el = int(time.time() - t0)
        if running and not shot_running:
            log('  t=%ds 【运行中】%r' % (el, running[:1]))
            th.pi.shot('aborted_01_running.png')
            shot_running = True
            log('    shot=aborted_01_running.png')
        if aborted:
            log('  t=%ds 【已中止】%r' % (el, aborted[:1]))
            if not shot_aborted:
                th.pi.shot('aborted_02_aborted.png')
                shot_aborted = True
                log('    shot=aborted_02_aborted.png')
            time.sleep(2.0)
            break
        if done and not aborted and shot_running:
            log('  t=%ds 【终态（未捕获已中止）】%r' % (el, done[:1]))
        time.sleep(0.8)
    # 终态复查
    time.sleep(2.0)
    xml = th.pi.dump('av_final')
    log('--- 终态文本 ---')
    for n in th.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        if any(k in blob for k in ('bash', 'sleep', '已中止', '执行成功', '执行失败', '运行中', '中止')):
            log('  %s %r' % (n['box'], blob.replace('\n', ' | ')[:200]))
    img = th.pi.shot('aborted_03_final.png')
    log('shot=aborted_03_final.png nonwhite=%.4f' % th.pi.nonwhite(img))
    log('summary: running_captured=%s aborted_captured=%s' % (shot_running, shot_aborted))
    with io.open(os.path.join(th.OUT, 't_aborted_evidence.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
