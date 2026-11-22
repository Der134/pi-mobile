"""B7 判据④补跑 v2：正确旋转到横屏后开团队面板并滚动找自检行。"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[b7l2] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('b7l2-start')

    size = ph.rotate('landscape')
    log(f'横屏截图尺寸 = {size}')
    if size != (3168, 1440):
        raise SystemExit('B7L2-FAIL: 未进入横屏')

    sweep.reset_to_home(landscape=True)
    ph.tap(*sweep.LAND_NAV['聊天'], wait=1.8)
    xml = ph.dump('b7l2_chat')
    hits = ph.find(xml, '团队', clickable=True)
    log('团队入口命中 = ' + repr(bool(hits)))
    if not hits:
        ph.shot('b7l2_chat_nohit', tag='b7l2')
    else:
        ph.tap(hits[0]['cx'], hits[0]['cy'], wait=1.6)
        found = None
        for i in range(6):
            x2 = ph.dump(f'b7l2_sheet{i}')
            rows = [t for t in texts(x2) if '自检与安全探针' in t]
            log(f'屏 {i}: 行命中={bool(rows)}；sheet 文本前 4 = ' +
                repr([t for t in texts(x2) if t][:4]))
            if rows:
                found = rows[0]
                break
            ph.swipe(1600, 1300, 1600, 600, ms=350, wait=0.8)
            time.sleep(0.4)
        log('横屏面板自检行 = ' + repr(found))
        log('判据④ = ' + repr(bool(found) and '自检失败' in found and '上次自检' not in found))
        ph.shot('b7l2_sheet_final', tag='b7l2')

    ph.rotate('portrait', wait=1.5)
    sweep.reset_to_home()
    with open(os.path.join(ph.OUT, 'b7_land2.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
