"""B8 诊断：为什么注册 uidemo2.ts 后引擎起不来。

只读取证：进程表 + 引擎页（hero/扩展卡/日志卡）+ 导出诊断包并 pull。
不写任何设置；清理另走 b8_cleanup.py。
"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[diag] ' + str(m))


def texts(xml):
    out = []
    for n in ph.nodes(xml):
        t = ((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
        if t:
            out.append(t)
    return out


def goto_engine():
    ph.wake_launch()
    xml = ph.dump('diag_nav')
    hits = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == '引擎']
    if hits:
        ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    else:
        ph.tap(180, 2924, wait=2.0)
    return ph.dump('diag_engine')


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('diag-start')

    ps = ph.sh('ps', '-A', '-o', 'PID,PPID,USER,NAME')
    rows = [r for r in ps.splitlines() if any(k in r for k in (' pi', 'node', 'app_process'))]
    log('进程表相关行 = ' + repr(rows[-8:]))

    xml = goto_engine()
    log('=== 引擎页文本 ===')
    for t in texts(xml):
        log('  ' + repr(t[:180]))

    # 尝试导出诊断包
    btn = [n for n in ph.nodes(xml) if '导出诊断包' in (n.get('content-desc') or '')]
    if btn:
        ph.tap(btn[0]['cx'], btn[0]['cy'], wait=4.0)
        xml2 = ph.dump('diag_after_export')
        for t in texts(xml2):
            if '导出' in t or '诊断' in t:
                log('  导出后: ' + repr(t[:160]))
        ph.shot('diag_after_export', tag='diag')
    else:
        log('「导出诊断包」按钮未找到')

    out = subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'ls', '-l',
                          '/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/'],
                         capture_output=True, timeout=60)
    log('diagnostics 目录: ' + out.stdout.decode('utf-8', 'ignore').replace('\n', ' | '))

    with open(os.path.join(ph.OUT, 'diag_b8.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
