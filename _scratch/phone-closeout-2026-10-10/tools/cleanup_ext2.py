"""清理扩展登记 v2：先回顶再向下扫描（修正方向）。"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[clean2] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def goto_settings():
    for _ in range(3):
        ph.wake_launch()
        nav = ph.dump('clean2_nav')
        hits = [n for n in ph.nodes(nav) if (n.get('content-desc') or '').startswith('设置')]
        if hits:
            ph.tap(hits[0]['cx'], hits[0]['cy'], wait=3.0)
            return True
        ph.force_stop_launch()
        time.sleep(4)
    return False


def scroll_top(tag):
    prev = None
    for i in range(10):
        xml = ph.dump(f'{tag}_top_{i:02d}')
        first = ph.nodes(xml)[0]['box'][1] if ph.nodes(xml) else None
        if prev == first:
            break
        prev = first
        ph.swipe(720, 1200, 720, 2600, ms=350, wait=0.6)
    return xml


def find_down(key, tag, tries=18):
    xml = None
    prev_sig = None
    for i in range(tries):
        xml = ph.dump(f'{tag}_{i:02d}')
        hits = [n for n in ph.nodes(xml) if key in (n.get('content-desc') or '')]
        if hits:
            return hits[0], xml
        sig = tuple((n.get('content-desc') or '')[:20] for n in ph.nodes(xml))[:8]
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
        if sig == prev_sig:
            break
        prev_sig = sig
    return None, xml


def remove_ext_card():
    goto_settings()
    scroll_top('clean2_card')
    card, xml = find_down('uidemo2.ts', 'clean2_card')
    if not card:
        log('--extension 卡未找到')
        return True
    y1, y2 = card['box'][1], card['box'][3]
    dels = [n for n in ph.nodes(xml) if n.get('clickable') == 'true'
            and not (n.get('content-desc') or '') and not (n.get('text') or '')
            and y1 <= n['cy'] <= y2 and n['cx'] > 1000]
    log(f'卡 box={card["box"]} 删除键={[n["box"] for n in dels]}')
    if not dels:
        return False
    ph.tap(dels[-1]['cx'], dels[-1]['cy'], wait=1.5)
    x2 = ph.dump('clean2_del_confirm')
    conf = [n for n in ph.nodes(x2) if (n.get('content-desc') or '').strip() in ('删除', '确定', '移除')]
    if conf:
        ph.tap(conf[0]['cx'], conf[0]['cy'], wait=1.5)
    gone = 'uidemo2.ts' not in '\n'.join(texts(ph.dump('clean2_after_del')))
    log(f'--extension 卡已删 = {gone}')
    return gone


def clear_editor():
    goto_settings()
    scroll_top('clean2_ed')
    row, _ = find_down('extensions（本地扩展路径）', 'clean2_ed')
    if not row:
        log('extensions 行未找到')
        return False
    log('行 = ' + repr((row.get('content-desc') or '').replace('\n', '/')))
    ph.tap(row['cx'], row['cy'], wait=2.0)
    fields = [n for n in ph.nodes(ph.dump('clean2_editor'))
              if (n.get('class') or '').endswith('EditText')]
    if not fields:
        return False
    ph.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
    for _ in range(160):
        ph.sh('input', 'keyevent', 'KEYCODE_DEL')
    ph.sh('input', 'keyevent', '111')
    time.sleep(0.8)
    save = [n for n in ph.nodes(ph.dump('clean2_editor2'))
            if (n.get('content-desc') or '').strip() == '保存']
    if not save:
        return False
    ph.tap(save[0]['cx'], save[0]['cy'], wait=2.0)
    goto_settings()
    scroll_top('clean2_chk')
    row2, _ = find_down('extensions（本地扩展路径）', 'clean2_chk')
    ok = bool(row2) and '0 项' in (row2.get('content-desc') or '')
    log('清空后 = ' + repr((row2.get('content-desc') or '').replace('\n', '/') if row2 else None))
    return ok


def start_engine():
    xml = ph.dump('clean2_nav2')
    hits = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == '引擎']
    if hits:
        ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.4)
    xml = ph.dump('clean2_engine_top')
    if any('运行中' in t and '前台 Service' in t for t in texts(xml)):
        log('引擎已在运行')
        return True
    btn = [n for n in ph.nodes(xml) if '启动引擎' in (n.get('content-desc') or '')]
    if not btn:
        log('启动引擎未找到')
        return False
    ph.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
    for _ in range(45):
        time.sleep(2)
        xml = ph.dump('clean2_engine_wait')
        if any('运行中' in t and '前台 Service' in t for t in texts(xml)):
            log('引擎已恢复运行中')
            return True
    log('引擎 90s 未恢复')
    return False


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('clean2-start')

    ok1 = remove_ext_card()
    ok2 = clear_editor()
    subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'rm', '-rf', '/sdcard/Download/pipocket-ext'],
                   capture_output=True, timeout=60)
    log('设备夹具目录已删')
    ok3 = start_engine()
    log(f'清理结果：--extension={ok1} settings={ok2} 引擎={ok3}')
    with open(os.path.join(ph.OUT, 'cleanup_ext2.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
