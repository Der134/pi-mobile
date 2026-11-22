# -*- coding: utf-8 -*-
"""手机：验证「除 21/22 外主题都有装饰图案」+ 交互区不被压住。

流程：记录当前主题 → 依次切到 01 便当盒网格 / 04 新野兽派 → 各截「聊天页」图（看背景图案与底部输入区）
→ 还原原主题并复读。
输出：<OUT>/p_motif.txt + shots_phone/motif_*.png
"""
import io
import os
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v138-2026-10-12'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots_phone')
os.makedirs(ph.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_nav(label, wait=1.6):
    xml = ph.dump('mt_nav_%s' % label)
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            ph.tap(n['cx'], n['cy'], wait)
            return True
    return False


def find(pat, xml=None, clickable_only=False):
    x = xml if xml is not None else ph.dump('mt_find')
    for n in ph.nodes(x):
        if clickable_only and n.get('clickable') != 'true':
            continue
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or ''))
        if re.search(pat, blob):
            return n, blob.replace('\n', ' | ')[:80]
    return None, ''


def open_theme_picker():
    """进入主题选择器：设置页「外观」组里的『选择主题』按钮（**不是** themes 路径行）。"""
    tap_nav('设置')
    xml = ph.dump('mt_set')
    for i in range(14):
        n, blob = find(r'选择主题', xml, clickable_only=True)
        if n is not None:
            ph.tap(n['cx'], n['cy'], 1.8)
            return True
        ph.swipe(720, 2500, 720, 1200, 400, 0.8)
        xml = ph.dump('mt_set%d' % (i + 1))
    return False


def main():
    log('=== 主题图案验证 %s ===' % time.strftime('%H:%M:%S'))
    ph.sh('am', 'force-stop', 'com.pipocket.pipoc')
    time.sleep(1.5)
    ph.sh('am', 'start', '-n', 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity')
    time.sleep(5.0)
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门')
        return
    if not open_theme_picker():
        log('FAIL: 未找到主题入口')
        return
    xml = ph.dump('mt_picker')
    # 记录当前选中主题（selected=true 的卡片）
    cur = None
    for n in ph.nodes(xml):
        blob = ((n.get('content-desc') or '') + ' | ' + (n.get('text') or ''))
        if n.get('selected') == 'true' or n.get('checked') == 'true':
            cur = blob.strip()[:40]
            break
    log('当前主题（selected 节点）= %r' % cur)
    names = [n for n in (('便当盒网格', 'motif_t01'), ('新野兽派', 'motif_t04'))]
    for zh, tag in names:
        n, blob = find(zh, clickable_only=True)
        if n is None:
            log('FAIL: 未找到主题卡 %s' % zh)
            continue
        ph.tap(n['cx'], n['cy'], 2.0)
        log('已切主题 → %s（节点 %r）' % (zh, blob))
        tap_nav('聊天')
        img = ph.shot('%s.png' % tag)
        log('  聊天页截图 %s.png（nonwhite=%.4f）' % (tag, ph.nonwhite(img)))
        # 回设置继续
        if not open_theme_picker():
            log('FAIL: 二次进入主题页失败')
            break
    # 还原
    if cur:
        base = cur.split('|')[0].strip()
        n, blob = find(re.escape(base), clickable_only=True)
        if n is not None:
            ph.tap(n['cx'], n['cy'], 2.0)
            log('已还原主题 → %s' % base)
        else:
            log('[warn] 未能定位原主题卡 %r，需人工确认' % base)
        xml2 = ph.dump('mt_restore')
        cur2 = None
        for nn in ph.nodes(xml2):
            if nn.get('selected') == 'true' or nn.get('checked') == 'true':
                cur2 = ((nn.get('content-desc') or '') + ' | ' + (nn.get('text') or '')).strip()[:40]
                break
        log('还原后 selected = %r' % cur2)
    log('终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 'p_motif.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
