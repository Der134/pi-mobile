"""清理扩展登记 v3 —— 可靠回顶 + 逐屏下扫 + 截图留证。"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[clear3] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def goto_settings():
    for _ in range(3):
        ph.wake_launch()
        nav = ph.dump('c3_nav')
        hits = [n for n in ph.nodes(nav) if (n.get('content-desc') or '').startswith('设置')]
        if hits:
            ph.tap(hits[0]['cx'], hits[0]['cy'], wait=3.0)
            return True
        ph.force_stop_launch()
        time.sleep(4)
    return False


def scroll_top():
    for _ in range(10):
        ph.swipe(720, 900, 720, 2600, ms=450, wait=0.5)   # 手指下滑 = 内容回顶
    return ph.dump('c3_top')


def scan_down(key, tag, tries=16):
    for i in range(tries):
        xml = ph.dump(f'{tag}_{i:02d}')
        hits = [n for n in ph.nodes(xml) if key in (n.get('content-desc') or '')]
        if hits:
            return hits[0], xml, i
        ph.swipe(720, 2600, 720, 900, ms=450, wait=0.9)
    return None, xml, tries


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('c3-start')

    goto_settings()
    top = scroll_top()
    log('回顶后首屏 = ' + repr([t for t in texts(top)][:3]))

    # ① --extension 卡
    card, xml, idx = scan_down('uidemo2.ts', 'c3_card')
    log(f'--extension 卡 = {bool(card)}（第 {idx} 屏）')
    if card:
        ph.shot('c3_01_card', tag='c3')
        y1, y2 = card['box'][1], card['box'][3]
        dels = [n for n in ph.nodes(xml) if n.get('clickable') == 'true'
                and not (n.get('content-desc') or '') and not (n.get('text') or '')
                and y1 <= n['cy'] <= y2 and n['cx'] > 1000]
        log(f'删除键={[n["box"] for n in dels]}')
        if dels:
            ph.tap(dels[-1]['cx'], dels[-1]['cy'], wait=1.5)
        else:
            ph.tap(card['cx'], card['cy'], wait=1.5)
        dlg = ph.dump('c3_card_dlg')
        log('卡点击后文本 = ' + repr([t for t in texts(dlg) if t][:14]))
        ph.shot('c3_02_card_dlg', tag='c3')
        conf = [n for n in ph.nodes(dlg) if (n.get('content-desc') or '').strip() in ('删除', '确定', '移除')]
        if conf:
            ph.tap(conf[0]['cx'], conf[0]['cy'], wait=1.5)
        gone = 'uidemo2.ts' not in '\n'.join(texts(ph.dump('c3_card_after')))
        log(f'--extension 卡已删 = {gone}')

    # ② settings 编辑器
    goto_settings()
    scroll_top()
    row, _, idx2 = scan_down('extensions（本地扩展路径）', 'c3_ed')
    log(f'extensions 行 = {bool(row)}（第 {idx2} 屏）')
    if row:
        log('行 = ' + repr((row.get('content-desc') or '').replace('\n', '/')))
        ph.tap(row['cx'], row['cy'], wait=2.0)
        fields = [n for n in ph.nodes(ph.dump('c3_editor'))
                  if (n.get('class') or '').endswith('EditText')]
        if fields:
            ph.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
            for _ in range(160):
                ph.sh('input', 'keyevent', 'KEYCODE_DEL')
            ph.sh('input', 'keyevent', '111')
            time.sleep(0.8)
            save = [n for n in ph.nodes(ph.dump('c3_editor2'))
                    if (n.get('content-desc') or '').strip() == '保存']
            if save:
                ph.tap(save[0]['cx'], save[0]['cy'], wait=2.0)
                log('编辑器已清空并保存')
            else:
                log('保存未找到')
        else:
            log('编辑器 EditText 未找到')

    # ③ 复读 + 引擎
    goto_settings()
    scroll_top()
    row2, _, _ = scan_down('extensions（本地扩展路径）', 'c3_chk')
    if row2:
        log('清空后行 = ' + repr((row2.get('content-desc') or '').replace('\n', '/')))
    subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'rm', '-rf', '/sdcard/Download/pipocket-ext'],
                   capture_output=True, timeout=60)
    log('设备夹具目录已删')

    nav = ph.dump('c3_nav2')
    hits = [n for n in ph.nodes(nav) if (n.get('content-desc') or '').strip() == '引擎']
    if hits:
        ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    for _ in range(6):
        ph.swipe(720, 900, 720, 2600, ms=400, wait=0.4)   # 引擎页回顶
    xml = ph.dump('c3_engine_top')
    if not any('运行中' in t and '前台 Service' in t for t in texts(xml)):
        btn = [n for n in ph.nodes(xml) if '启动引擎' in (n.get('content-desc') or '')]
        if btn:
            ph.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
            for _ in range(45):
                time.sleep(2)
                xml = ph.dump('c3_engine_wait')
                if any('运行中' in t and '前台 Service' in t for t in texts(xml)):
                    break
    ok = any('运行中' in t and '前台 Service' in t for t in texts(xml))
    log(f'引擎恢复 = {ok}')
    ph.shot('c3_03_engine', tag='c3')

    with open(os.path.join(ph.OUT, 'clear3.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
