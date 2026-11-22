# -*- coding: utf-8 -*-
"""平板：重装引擎资产（assetVersion 9→10）→ 强重启引擎 → 校验 pi 1.1.0。

判据（LESSONS L69）：合并语义节点 ≠ 按钮热区 ⇒ 水平扫描 + 状态文本判据。
输出：<OUT>/t_reinstall.txt（UTF-8）+ shots/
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


def go_engine():
    xml = th.pi.dump('ri_nav')
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == '引擎':
            th.tap(n, 2.2)
            return True
    return False


def find(xml, *keys, clickable=None):
    out = []
    for n in th.nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if all(k in blob for k in keys):
            out.append(n)
    return out


def main():
    log('=== 平板重装引擎资产 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('reinstall'))
    go_engine()
    xml = th.pi.dump('ri_before')
    card = find(xml, '重装引擎资产', clickable=True)
    if not card:
        log('未找到「重装引擎资产」可点节点 ⇒ 资产可能已就绪')
        return
    box = card[0]['box']
    log('卡 box=%s desc=%r' % (box, (card[0].get('content-desc') or '')[:120]))
    x1, y1, x2, y2 = box
    cy = (y1 + y2) // 2
    w = x2 - x1
    ok = False
    for xf in (0.84, 0.78, 0.90, 0.72, 0.66):
        x = int(x1 + xf * w)
        log('  扫描点 xf=%.2f → (%d,%d)' % (xf, x, cy))
        th.pi.tap(x, cy, 2.5)
        d = th.pi.dump('ri_try_%d' % int(xf * 100))
        if any(k in d for k in ('已解压', '解压中', '重装中', '安装中', '安装完成')):
            log('  命中：出现进度文本')
            ok = True
            break
        if '重装引擎资产' not in d:
            log('  命中：按钮已消失（进入其它状态）')
            ok = True
            break
    log('触发结果 ok=%s' % ok)
    # 轮询解压完成（最多 180s）
    done = False
    for i in range(60):
        time.sleep(3.0)
        d = th.pi.dump('ri_poll%02d' % i)
        card2 = find(d, '重装引擎资产', clickable=True)
        if card2 and not any(k in d for k in ('已解压', '解压中', '重装中', '安装中')):
            log('  t=%ds 按钮回到「重装引擎资产」且无进度 ⇒ 视为完成' % (i * 3))
            done = True
            break
        if any(k in d for k in ('已解压', '安装完成')):
            log('  t=%ds 进度文本：%r' % (i * 3, [k for k in ('已解压', '安装完成') if k in d]))
        if find(d, '连通性自检', clickable=True):
            log('  t=%ds 卡片已切到 ready==true（出现连通性自检）⇒ 完成' % (i * 3))
            done = True
            break
    log('解压完成 done=%s' % done)
    # 强重启引擎（此时 ready==true，按钮组 = 连通性自检/停止引擎/强制重启；只点「强制重启」）
    d = th.pi.dump('ri_ready')
    rr = find(d, '强制重启', clickable=True)
    if rr:
        log('点「强制重启」 box=%s' % (rr[0]['box'],))
        th.pi.tap(rr[0]['cx'], rr[0]['cy'], 1.5)
        d2 = th.pi.dump('ri_confirm')
        yes = find(d2, '确认', clickable=True) or find(d2, '重启', clickable=True)
        if yes:
            log('  确认弹层 → 点 %r' % ((yes[0].get('content-desc') or yes[0].get('text'))[:20],))
            th.pi.tap(yes[0]['cx'], yes[0]['cy'], 1.5)
    else:
        log('[warn] 未找到「强制重启」按钮')
    time.sleep(8.0)
    d = th.pi.dump('ri_final')
    for n in th.nodes(d):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        if any(k in blob for k in ('pi 版本', 'assetVersion', '引擎运行中', '引擎已停止', '1.1.0', '1.0.4')):
            log('  %s clk=%s %r' % (n['box'], n.get('clickable'), blob.replace('\n', ' | ')[:200]))
    img = th.pi.shot('reinstall_done.png')
    log('shot=reinstall_done.png nonwhite=%.4f' % th.pi.nonwhite(img))
    with io.open(os.path.join(th.OUT, 't_reinstall.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
