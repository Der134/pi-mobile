"""设备还原：主题 21 / 工作区回 pi agent·workspace / 删探针会话与夹具 / 清代理 / 恢复旋转息屏。"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402
import b7  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[restore] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def send_cmd(cmd):
    sweep.reset_to_home()
    xml = ph.dump('rst_chat')
    comp = [n for n in ph.nodes(xml) if (n.get('class') or '').endswith('EditText')]
    if not comp:
        log('composer 未找到')
        return
    ph.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
    ph.sh('input', 'text', cmd.replace(' ', '%s'))
    time.sleep(0.4)
    ph.sh('input', 'keyevent', '66')
    time.sleep(3.0)


def delete_sessions(keys):
    sweep.reset_to_home()
    ph.tap(540, 2924, wait=2.0)          # 会话页
    xml = ph.dump('rst_sess')
    log('会话卡片样例 = ' + repr([t for t in texts(xml) if '今天' in t or '条' in t][:6]))
    for key in keys:
        for attempt in range(4):
            card = None
            xml = None
            for i in range(10):
                xml = ph.dump(f'rst_sess_{i:02d}')
                cards = [n for n in ph.nodes(xml) if key in (n.get('content-desc') or '')]
                if cards:
                    card = cards[0]
                    break
                ph.swipe(720, 2500, 720, 1300, ms=450, wait=0.9)
            if not card:
                break
            ph.sh('input', 'swipe', str(card['cx']), str(card['cy']),
                  str(card['cx']), str(card['cy']), '1200')
            time.sleep(1.5)
            menu = ph.dump('rst_sess_menu')
            item = [n for n in ph.nodes(menu) if '删除会话' in (n.get('content-desc') or '')]
            if not item:
                log(f'删除菜单未出现（{key}）')
                break
            ph.tap(item[0]['cx'], item[0]['cy'], wait=1.5)
            conf = ph.dump('rst_sess_confirm')
            ok = [n for n in ph.nodes(conf) if (n.get('content-desc') or '').strip() == '删除']
            if ok:
                ph.tap(ok[0]['cx'], ok[0]['cy'], wait=2.0)
            log(f'已删会话（{key}）')


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('rst-start')

    # 1) 工作区回原
    send_cmd('/cd /storage/emulated/0/pi agent/workspace')
    xml = ph.dump('rst_after_cd')
    log('回工作区后页头 = ' + repr([t for t in texts(xml) if 'pi agent' in t or 'Download' in t][:2]))

    # 2) 删探针会话
    delete_sessions(['F3 跨工作区导入验证', 'read /s', '连通性自检'])

    # 3) 代理确认清空（幂等）
    try:
        b7.set_proxy('')
        log('代理已确认清空')
    except Exception as e:  # noqa: BLE001
        log('代理清空 EXC: ' + repr(e))

    # 4) 主题回 21
    try:
        sweep.select_theme(21)
        name, delta, got = sweep.verify_theme(21)
        log(f'主题复核 = {name} Δ{delta} probes={[ph.hexs(g) for g in got]}')
        ph.shot('rst_theme21', tag='rst')
    except Exception as e:  # noqa: BLE001
        log('主题还原 EXC: ' + repr(e))

    # 5) 删夹具 + 恢复旋转/息屏
    subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'rm', '-f',
                    '/sdcard/Download/f3probe2.jsonl', '/sdcard/Download/f5session.jsonl'],
                   capture_output=True, timeout=60)
    log('设备夹具已删')
    ph.rotate('portrait', wait=1.0)
    ph.free_rotation()
    ph.keep_awake(False)
    log('旋转/息屏已恢复')

    # 6) 终态复读
    xml = ph.dump('rst_final')
    log('终态页头 = ' + repr([t for t in texts(xml) if 'pi agent' in t or 'Download' in t][:2]))
    with open(os.path.join(ph.OUT, 'restore.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
