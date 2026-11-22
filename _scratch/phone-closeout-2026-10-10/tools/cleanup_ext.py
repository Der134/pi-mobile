"""清理扩展登记（两处）+ 设备夹具，并验证引擎恢复。

1) `--extension` 卡（settings 页「扩展（重启引擎生效）」）删除 uidemo2.ts；
2) `extensions（本地扩展路径）` 编辑器清空（uidemo2js.js）；
3) 删 /sdcard/Download/pipocket-ext/；
4) 启动引擎 → 必须到「运行中」（无扩展 ⇒ 不触发 jiti 缺失）。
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
    ph.log('[clean] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def goto_settings():
    for _ in range(3):
        ph.wake_launch()
        nav = ph.dump('clean_nav')
        hits = [n for n in ph.nodes(nav) if (n.get('content-desc') or '').startswith('设置')]
        if hits:
            ph.tap(hits[0]['cx'], hits[0]['cy'], wait=3.0)
            return True
        ph.force_stop_launch()
        time.sleep(4)
    return False


def remove_ext_card():
    goto_settings()
    xml = None
    card = None
    for i in range(14):
        xml = ph.dump(f'clean_set_{i:02d}')
        cards = [n for n in ph.nodes(xml) if 'uidemo2.ts' in (n.get('content-desc') or '')]
        if cards:
            card = cards[0]
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    if not card:
        log('--extension 卡未找到（可能已删）')
        return True
    y1, y2 = card['box'][1], card['box'][3]
    dels = [n for n in ph.nodes(xml) if n.get('clickable') == 'true'
            and not (n.get('content-desc') or '') and not (n.get('text') or '')
            and y1 <= n['cy'] <= y2 and n['cx'] > 1000]
    log(f'卡 box={card["box"]} 删除键候选={[n["box"] for n in dels]}')
    if not dels:
        return False
    ph.tap(dels[-1]['cx'], dels[-1]['cy'], wait=1.5)
    x2 = ph.dump('clean_del_confirm')
    conf = [n for n in ph.nodes(x2) if (n.get('content-desc') or '').strip() in ('删除', '确定', '移除')]
    if conf:
        ph.tap(conf[0]['cx'], conf[0]['cy'], wait=1.5)
    gone = 'uidemo2.ts' not in '\n'.join(texts(ph.dump('clean_after_del')))
    log(f'--extension 卡已删 = {gone}')
    return gone


def clear_settings_editor():
    goto_settings()
    row = None
    for i in range(14):
        xml = ph.dump(f'clean_ed_{i:02d}')
        rows = [n for n in ph.nodes(xml)
                if (n.get('content-desc') or '').startswith('extensions（本地扩展路径）')]
        if rows:
            row = rows[0]
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    if not row:
        log('extensions 行未找到')
        return False
    log('行 = ' + repr((row.get('content-desc') or '').replace('\n', '/')))
    ph.tap(row['cx'], row['cy'], wait=2.0)
    xml = ph.dump('clean_editor')
    fields = [n for n in ph.nodes(xml) if (n.get('class') or '').endswith('EditText')]
    if not fields:
        return False
    ph.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
    for _ in range(160):
        ph.sh('input', 'keyevent', 'KEYCODE_DEL')
    ph.sh('input', 'keyevent', '111')
    time.sleep(0.8)
    save = [n for n in ph.nodes(ph.dump('clean_editor2'))
            if (n.get('content-desc') or '').strip() == '保存']
    if not save:
        log('保存未找到')
        return False
    ph.tap(save[0]['cx'], save[0]['cy'], wait=2.0)
    # 复读
    goto_settings()
    for i in range(14):
        xml = ph.dump(f'clean_chk_{i:02d}')
        rows = [n for n in ph.nodes(xml)
                if (n.get('content-desc') or '').startswith('extensions（本地扩展路径）')]
        if rows:
            log('清空后行 = ' + repr((rows[0].get('content-desc') or '').replace('\n', '/')))
            return '0 项' in (rows[0].get('content-desc') or '')
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.8)
    return False


def start_engine():
    xml = ph.dump('clean_engine_nav')
    hits = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == '引擎']
    if hits:
        ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.4)
    xml = ph.dump('clean_engine_top')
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
        xml = ph.dump('clean_engine_wait')
        if any('运行中' in t and '前台 Service' in t for t in texts(xml)):
            log('引擎已恢复运行中')
            return True
    log('引擎 90s 未恢复')
    ph.shot('clean_engine_fail', tag='clean')
    return False


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('clean-start')

    ok1 = remove_ext_card()
    ok2 = clear_settings_editor()
    subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'rm', '-rf', '/sdcard/Download/pipocket-ext'],
                   capture_output=True, timeout=60)
    log('设备夹具目录已删')
    ok3 = start_engine()
    log(f'清理结果：--extension={ok1} settings={ok2} 引擎={ok3}')
    with open(os.path.join(ph.OUT, 'cleanup_ext.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
