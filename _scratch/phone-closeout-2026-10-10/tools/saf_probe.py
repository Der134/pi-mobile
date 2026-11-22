"""A8 阶段 1：appops deny → 确认「免授权：导入系统目录」入口出现 → 打开系统选择器并截图。

可逆：结束时如未继续 E2E，调用方负责 appops allow 还原。
"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[safp] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('safp-start')

    r = subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'appops', 'set', '--uid',
                        'com.pipocket.pipoc', 'MANAGE_EXTERNAL_STORAGE', 'deny'],
                       capture_output=True, timeout=60)
    log('appops deny rc=' + str(r.returncode) + ' out=' + r.stdout.decode('utf-8', 'ignore').strip())
    o = ph.sh('appops', 'get', 'com.pipocket.pipoc', 'MANAGE_EXTERNAL_STORAGE')
    log('appops 回读 = ' + repr(o.strip()))

    ph.force_stop_launch()
    time.sleep(5)
    sweep.reset_to_home()
    ph.tap(180, 2924, wait=2.0)
    btn = None
    for i in range(8):
        xml = ph.dump(f'safp_eng_{i:02d}')
        hits = [n for n in ph.nodes(xml) if '更换工作区' in (n.get('content-desc') or '')]
        if hits:
            btn = hits[0]
            break
        ph.swipe(30, 2500, 30, 1300, ms=400, wait=0.8)
    log('更换工作区 = ' + repr(bool(btn)))
    if not btn:
        raise SystemExit('SAFP-FAIL: 更换工作区未找到')
    ph.tap(btn['cx'], btn['cy'], wait=2.0)
    pick = ph.dump('safp_picker')
    log('选择器文本 = ' + repr([t for t in texts(pick) if t][:21]))
    ph.shot('safp_01_picker', tag='safp')
    imp = [n for n in ph.nodes(pick) if '导入系统目录' in (n.get('content-desc') or '')
           or '导入系统目录' in (n.get('text') or '')]
    log('免授权入口 = ' + repr(bool(imp)))
    if imp:
        ph.tap(imp[0]['cx'], imp[0]['cy'], wait=4.0)
        time.sleep(2)
        sysx = ph.dump('safp_system')
        log('系统前台 = ' + ph.focused())
        log('系统文本 = ' + repr([t for t in texts(sysx) if t][:18]))
        log('系统可点 = ' + repr([(n['box'], ((n.get('content-desc') or '') or (n.get('text') or ''))[:36])
                                 for n in ph.clickables(sysx)][:14]))
        ph.shot('safp_02_system', tag='safp')

    with open(os.path.join(ph.OUT, 'safp.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
