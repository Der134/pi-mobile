"""§7 手机侧冒烟 · 第二组：F3（/tree、/import）与 F5（图片会话渲染）。"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

L = []
NAV = {'引擎': (180, 2924), '会话': (540, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}


def log(m):
    L.append(str(m))
    ph.log('[s2] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def send_cmd(cmd):
    xml = ph.dump('s2_chat')
    comp = [n for n in ph.nodes(xml) if (n.get('class') or '').endswith('EditText')]
    if not comp:
        raise RuntimeError('composer 未找到')
    ph.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
    ph.sh('input', 'text', cmd.replace(' ', '%s'))
    time.sleep(0.4)
    ph.sh('input', 'keyevent', '66')
    time.sleep(4.0)
    return ph.dump('s2_after')


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('s2-start')
    for fn in ('f3probe2.jsonl', 'f5session.jsonl'):
        src = os.path.join(ph.ROOT, '_scratch',
                           'f3-verify-2026-10-09' if fn.startswith('f3') else 'f5-verify-2026-10-09', fn)
        r = subprocess.run([ph.ADB, '-s', ph.SERIAL, 'push', src, '/sdcard/Download/' + fn],
                           capture_output=True, timeout=120)
        log(f'push {fn} rc={r.returncode}')
    sweep.reset_to_home()

    # F3 /tree
    xml = send_cmd('/tree')
    log('F3 /tree 回执 = ' + repr([t for t in texts(xml) if ('树' in t or '分支' in t or '端点' in t)][:5]))
    ph.shot('s2_01_tree', tag='s2')

    # F3 /import（小夹具）
    xml = send_cmd('/import /sdcard/Download/f3probe2.jsonl')
    log('F3 /import 回执 = ' + repr([t for t in texts(xml) if ('导入' in t or '切换' in t or '条' in t)][:6]))
    ph.shot('s2_02_import', tag='s2')

    # F5 /import（图片会话）
    xml = send_cmd('/import /sdcard/Download/f5session.jsonl')
    log('F5 /import 回执 = ' + repr([t for t in texts(xml) if ('导入' in t or '切换' in t or '条' in t)][:6]))
    time.sleep(2)
    ph.sh('input', 'keyevent', '111')      # 无对话框时 ESC 用于收键盘
    time.sleep(1.0)
    ph.shot('s2_03_f5_chat_ime', tag='s2')
    # 干净重拉一张（确保无键盘遮挡）
    ph.force_stop_launch()
    time.sleep(6)
    sweep.reset_to_home()
    ph.shot('s2_04_f5_chat_clean', tag='s2')
    xml2 = ph.dump('s2_final')
    log('F5 会话首屏文本样例 = ' + repr([t for t in texts(xml2) if t][:10]))

    with open(os.path.join(ph.OUT, 'spots2.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
