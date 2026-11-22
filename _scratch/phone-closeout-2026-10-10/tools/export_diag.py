"""导出诊断包并 pull 最新文件（引擎页滚动定位）。"""
import glob
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

DIAG_DIR = '/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/'
LOCAL = os.path.join(ph.OUT, 'diag')


def main():
    ph.wake_launch()
    ph.rotate('portrait')
    ph.assert_foreground('export-start')
    # 到引擎页并回顶
    xml = ph.dump('exp_nav')
    hits = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == '引擎']
    if hits:
        ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.4)

    btn = None
    for i in range(8):
        xml = ph.dump(f'exp_page_{i:02d}')
        hits = [n for n in ph.nodes(xml) if '导出诊断包' in (n.get('content-desc') or '')]
        if hits:
            btn = hits[0]
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.8)
    if not btn:
        raise SystemExit('EXPORT-FAIL: 导出诊断包未找到')
    ph.tap(btn['cx'], btn['cy'], wait=5.0)
    out = ph.sh('ls', '-t', DIAG_DIR)
    names = [x for x in out.split() if x.startswith('diagnostics-')]
    if not names:
        raise SystemExit('EXPORT-FAIL: 诊断目录为空')
    latest = names[0]
    os.makedirs(LOCAL, exist_ok=True)
    dst = os.path.join(LOCAL, latest)
    subprocess.run([ph.ADB, '-s', ph.SERIAL, 'pull', DIAG_DIR + latest, dst],
                   capture_output=True, timeout=120)
    print('LATEST=', latest)
    print('LOCAL=', dst)
    with open(os.path.join(ph.OUT, 'diag_latest.txt'), 'w', encoding='utf-8') as f:
        f.write(dst + '\n')


if __name__ == '__main__':
    main()
