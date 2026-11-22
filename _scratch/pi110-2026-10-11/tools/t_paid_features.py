# -*- coding: utf-8 -*-
"""平板最小付费取证：① 成功工具卡 durationMs 徽标；② 中止路径 agent_settled.aborted。

零成本纪律：只发两条最小 prompt（deepseek-flash），不点「连通性自检」。
输出：<OUT>/t_paid_features.txt + shots/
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
    xml = th.pi.dump('pf_nav_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, wait)
            return True
    return False


def composer():
    xml = th.pi.dump('pf_chat')
    for n in th.nodes(xml):
        if 'EditText' in (n.get('class') or ''):
            return n
    return None


def action(xml, key):
    for n in th.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if key in blob:
            return n
    return None


def send(prompt):
    c = composer()
    if c is None:
        log('  FAIL: 未找到 composer')
        return False
    th.pi.tap(c['cx'], c['cy'], 0.8)
    th.pi.sh('input', 'text', prompt)
    time.sleep(0.8)
    d = th.pi.dump('pf_typed')
    btn = action(d, '发送')
    if btn is None:
        log('  FAIL: 未找到发送键')
        return False
    th.pi.tap(btn['cx'], btn['cy'], 1.0)
    log('  已发送: %s' % prompt)
    return True


def tool_cards(xml):
    out = []
    for n in th.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        if 'bash' in blob and any(k in blob for k in ('运行中', '执行成功', '已中止', '执行失败')):
            out.append((n['box'], blob.replace('\n', ' | ')[:200]))
    return out


def wait_for(fn, timeout=90, tag=''):
    t0 = time.time()
    while time.time() - t0 < timeout:
        d = th.pi.dump('pf_%s' % tag)
        hit = fn(d)
        if hit:
            return d, hit
        time.sleep(2.0)
    return th.pi.dump('pf_%s_timeout' % tag), None


def main():
    log('=== 平板最小付费取证 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('paid'))
    tap_rail('聊天')
    # ① 成功工具卡（durationMs 徽标）
    log('[1] 成功路径：bash echo')
    if send('Use%sthe%sbash%stool%sto%srun:%secho%sPI110'):
        _d, hit = wait_for(lambda x: (tool_cards(x) or None), timeout=120, tag='ok1')
        log('  工具卡 = %r' % (hit,))
        time.sleep(3)
        d = th.pi.dump('pf_ok2')
        log('  复查 = %r' % (tool_cards(d),))
        img = th.pi.shot('paid_tool_success.png')
        log('  shot=paid_tool_success.png nonwhite=%.4f' % th.pi.nonwhite(img))
    # ② 中止路径（aborted）
    log('[2] 中止路径：bash sleep 12')
    if send('Use%sthe%sbash%stool%sto%srun:%ssleep%s12'):
        d, hit = wait_for(lambda x: (tool_cards(x) or None), timeout=120, tag='sleep')
        log('  工具卡(运行中) = %r' % (hit,))
        d2 = th.pi.dump('pf_run')
        stop = action(d2, '停止') or action(d2, '中止')
        if stop is None:
            log('  [warn] 未找到停止键；候选动作：')
            for n in th.nodes(d2):
                if n.get('clickable') == 'true':
                    log('    %s %r' % (n['box'], ((n.get('content-desc') or '') + (n.get('text') or ''))[:40]))
        else:
            log('  点停止 box=%s' % (stop['box'],))
            th.pi.tap(stop['cx'], stop['cy'], 1.5)
        _d3, hit3 = wait_for(lambda x: [c for c in tool_cards(x) if '已中止' in c[1]] or None,
                             timeout=60, tag='abo')
        log('  中止后工具卡 = %r' % (hit3,))
        img = th.pi.shot('paid_tool_aborted.png')
        log('  shot=paid_tool_aborted.png nonwhite=%.4f' % th.pi.nonwhite(img))
        log('  终态文本片段：')
        d4 = th.pi.dump('pf_final')
        for n in th.nodes(d4):
            blob = ((n.get('content-desc') or '') + (n.get('text') or '')).strip()
            if any(k in blob for k in ('已中止', '执行成功', '执行失败', '中止', 'DONE', 'OK')):
                log('    %s %r' % (n['box'], blob.replace('\n', ' | ')[:160]))
    with io.open(os.path.join(th.OUT, 't_paid_features.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
