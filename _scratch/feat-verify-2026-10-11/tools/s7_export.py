# -*- coding: utf-8 -*-
"""07 导出诊断包 → 拉回最新 txt → 抽取 settings.json 段 + defaultTools。"""
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402

DIAG_DIR = '/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/'
DIAG_LOCAL = os.path.join(tb.OUT, 'diag')


def diag_names():
    out = tb.sh('ls', '-t', DIAG_DIR)
    return [x.strip() for x in out.split() if x.strip().startswith('diagnostics-')]


def main():
    tb.log('--- S7 export diagnostics ---')
    tb.assert_foreground('s7-before')
    before = diag_names()
    tb.log('DIAG_BEFORE_N=%d newest=%s' % (len(before), before[0] if before else '-'))

    xml = tb.dump('07a_engine')
    hits = [n for n in tb.nodes(xml) if '导出诊断包' in (n.get('content-desc') or '')
            and n.get('clickable') == 'true']
    if not hits:
        for _ in range(6):
            tb.swipe(1068, 2800, 1068, 1400, ms=400, wait=1.0)
            xml = tb.dump('07a_engine')
            hits = [n for n in tb.nodes(xml) if '导出诊断包' in (n.get('content-desc') or '')
                    and n.get('clickable') == 'true']
            if hits:
                break
    if not hits:
        raise SystemExit('EXPORT-BTN-NOT-FOUND')
    b = hits[0]
    tb.log('EXPORT_BTN desc=%r box=%s' % (b.get('content-desc'), b['box']))
    tb.tap(b['cx'], b['cy'], wait=3.0)
    tb.assert_foreground('s7-after-tap')
    tb.shot('07_export_tapped')

    latest = None
    for _ in range(10):
        names = diag_names()
        new = [n for n in names if n not in before]
        if new:
            latest = new[0]
            break
        time.sleep(2.0)
    if not latest:
        # 可能是点击无效果（提示/位置失效）
        tb.log('NO_NEW_DIAG_FILE; existing=%s' % str(diag_names()[:3]))
        xml = tb.dump('07b_after_tap_ui')
        for n in tb.nodes(xml):
            d = (n.get('content-desc') or '')
            if d and ('诊断' in d or '导出' in d or '已' in d):
                tb.log('  UI: %r box=%s' % (d[:80], n['box']))
        raise SystemExit('EXPORT-NO-NEW-FILE')

    tb.log('NEW_DIAG=%s' % latest)
    os.makedirs(DIAG_LOCAL, exist_ok=True)
    dst = os.path.join(DIAG_LOCAL, 'after-4b-' + latest)
    r = tb.pull(DIAG_DIR + latest, dst)
    tb.log('PULL: %s' % r.strip()[:200])
    txt = open(dst, encoding='utf-8', errors='ignore').read()
    tb.log('DIAG_BYTES=%d' % len(txt))

    # 抽取 settings.json 段（到下一个 ════ 分隔）
    m = re.search(r'════ settings\.json.*?════\n(.*?)(?=\n════|\Z)', txt, re.S)
    if not m:
        raise SystemExit('SETTINGS-SECTION-NOT-FOUND')
    sec = m.group(1).strip()
    with open(os.path.join(tb.OUT, 'settings_section.txt'), 'w', encoding='utf-8') as f:
        f.write(sec + '\n')
    tb.log('SETTINGS_SECTION:\n' + sec)
    dt = re.search(r'"defaultTools"\s*:\s*\[(.*?)\]', sec, re.S)
    if not dt:
        tb.log('defaultTools: <KEY ABSENT>')
    else:
        items = [x.strip().strip('",') for x in dt.group(1).replace('\n', ' ').split(',')
                 if x.strip()]
        tb.log('defaultTools_RAW=%s' % str(items))
        plain = [i for i in items if i and not (i.startswith('+') or i.startswith('-'))]
        tb.log('VERDICT: %s (plain=%s, delta=%s)'
               % ('PASS(纯增量/缺省)' if not plain else 'FAIL(plain 全列表)',
                  str(plain), str([i for i in items if i.startswith(('+', '-'))])))


if __name__ == '__main__':
    main()
