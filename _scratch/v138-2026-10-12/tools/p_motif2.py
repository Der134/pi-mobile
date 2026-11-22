# -*- coding: utf-8 -*-
"""手机：主题装饰图案验证（处理弹层）+ 还原原主题。

流程：关弹层 → 聊天页截图（01 便当盒网格）→ 切 04 新野兽派 → 聊天页截图 → 还原 02 瑞士极简 → 复读 selected。
输出：<OUT>/p_motif2.txt + shots_phone/motif2_*.png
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


def nodes_with(xml, pat, clickable=False):
    out = []
    for n in ph.nodes(xml):
        if clickable and n.get('clickable') != 'true':
            continue
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or ''))
        if re.search(pat, blob):
            out.append((n, blob.replace('\n', ' | ')[:70]))
    return out


def tap_nav(label, wait=1.6):
    xml = ph.dump('m2_nav_%s' % label)
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            ph.tap(n['cx'], n['cy'], wait)
            return True
    return False


def close_sheet():
    """关主题弹层：优先点 ✕（关闭/Close 语义），否则点弹层外空白（顶部区域）。"""
    xml = ph.dump('m2_close')
    for pat in (r'关闭', r'Close', r'✕', r'cancel'):
        hits = nodes_with(xml, pat, clickable=True)
        if hits:
            ph.tap(hits[0][0]['cx'], hits[0][0]['cy'], 1.2)
            log('  关弹层：点 %r' % hits[0][1])
            return True
    # 兜底：点顶部状态栏下方（弹层外）
    ph.tap(720, 200, 1.2)
    log('  关弹层：点弹层外空白')
    return True


def open_picker():
    tap_nav('设置')
    xml = ph.dump('m2_set')
    for i in range(14):
        hits = nodes_with(xml, r'选择主题', clickable=True)
        if hits:
            ph.tap(hits[0][0]['cx'], hits[0][0]['cy'], 1.8)
            return True
        ph.swipe(720, 2500, 720, 1200, 400, 0.8)
        xml = ph.dump('m2_set%d' % (i + 1))
    return False


def pick(name):
    xml = ph.dump('m2_pick')
    hits = nodes_with(xml, re.escape(name), clickable=True)
    if not hits:
        return False, None
    ph.tap(hits[0][0]['cx'], hits[0][0]['cy'], 2.0)
    return True, hits[0][1]


def selected_theme():
    xml = ph.dump('m2_sel')
    for n in ph.nodes(xml):
        if n.get('selected') == 'true' or n.get('checked') == 'true':
            return ((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip()[:50]
    return None


def main():
    log('=== 主题图案验证（含还原）%s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门')
        return
    # 当前弹层还开着（上一轮遗留）→ 关掉
    close_sheet()
    log('当前 selected = %r' % selected_theme())
    # 01 已选中：直接看聊天页
    tap_nav('聊天')
    img = ph.shot('motif2_t01.png')
    log('01 聊天页截图 motif2_t01.png（nonwhite=%.4f）' % ph.nonwhite(img))
    # 切 04
    if open_picker():
        ok, blob = pick('新野兽派')
        log('切 04 新野兽派 = %s（%r）' % (ok, blob))
        log('  切后 selected = %r' % selected_theme())
        close_sheet()
        tap_nav('聊天')
        img = ph.shot('motif2_t04.png')
        log('04 聊天页截图 motif2_t04.png（nonwhite=%.4f）' % ph.nonwhite(img))
    else:
        log('FAIL: 打不开主题选择器')
    # 还原 02 瑞士极简
    if open_picker():
        ok, blob = pick('瑞士极简')
        log('还原 02 瑞士极简 = %s（%r）' % (ok, blob))
        sel = selected_theme()
        log('  还原后 selected = %r' % sel)
        close_sheet()
    else:
        log('FAIL: 还原时打不开主题选择器')
    log('终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 'p_motif2.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
