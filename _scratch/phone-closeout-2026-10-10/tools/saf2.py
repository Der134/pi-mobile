"""A8 手机侧 SAF：从引擎页「更换工作区」进入选择器，找导入入口并打开系统选择器。"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[saf2] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def dismiss_overlays():
    for _ in range(4):
        xml = ph.dump('saf2_dismiss')
        d = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == 'Dismiss'
             and n.get('clickable') == 'true']
        if d:
            ph.tap(d[0]['cx'], d[0]['cy'], wait=1.2)
            continue
        scrim = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == 'Scrim']
        if scrim:
            ph.tap(720, 300, wait=1.2)
            continue
        break


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('saf2-start')
    ph.force_stop_launch()          # 弹层（team sheet）遮挡时改用干净重拉
    time.sleep(5)
    dismiss_overlays()
    sweep.reset_to_home()
    ph.tap(180, 2924, wait=2.0)          # 引擎
    # 找「更换工作区…」
    btn = None
    for i in range(8):
        xml = ph.dump(f'saf2_eng_{i:02d}')
        hits = [n for n in ph.nodes(xml) if '更换工作区' in (n.get('content-desc') or '')]
        if hits:
            btn = hits[0]
            break
        ph.swipe(30, 2500, 30, 1300, ms=400, wait=0.8)
    log('更换工作区按钮 = ' + repr(bool(btn)))
    if not btn:
        raise SystemExit('SAF2-FAIL: 更换工作区未找到')
    ph.tap(btn['cx'], btn['cy'], wait=2.0)
    pick = ph.dump('saf2_picker')
    log('选择器文本 = ' + repr([t for t in texts(pick) if t][:20]))
    ph.shot('saf2_01_picker', tag='saf2')
    imp = [n for n in ph.nodes(pick) if '导入' in (n.get('content-desc') or '')
           or '导入' in (n.get('text') or '')]
    log('导入入口 = ' + repr([(n.get('content-desc') or n.get('text') or '')[:60] for n in imp]))
    if imp:
        target = imp[0]
        ph.tap(target['cx'], target['cy'], wait=3.0)
        time.sleep(2)
        sysx = ph.dump('saf2_system')
        focus = ph.focused()
        log('系统选择器前台 = ' + focus)
        log('系统选择器文本 = ' + repr([t for t in texts(sysx) if t][:15]))
        log('系统选择器可点 = ' + repr([(n['box'], (n.get('content-desc') or '')[:30])
                                       for n in ph.clickables(sysx)][:12]))
        ph.shot('saf2_02_system', tag='saf2')
    with open(os.path.join(ph.OUT, 'saf2.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
