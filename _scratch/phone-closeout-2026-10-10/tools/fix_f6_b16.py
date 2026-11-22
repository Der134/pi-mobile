"""修正补跑：F6 安装确认框（输入回读）+ B16 diagCompactFrames 开关（checked 属性）。"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402
import spots1  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[fix] ' + str(m))


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('fix-start')

    # ---- F6：安装确认框 ----
    try:
        xml = spots1.settings_find('列出已安装', 'fix_f6')
        inst = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == '安装']
        ph.tap(inst[0]['cx'], inst[0]['cy'], wait=2.0)
        dlg = ph.dump('fix_f6_dlg')
        fields = [n for n in ph.nodes(dlg) if (n.get('class') or '').endswith('EditText')]
        ph.tap(fields[0]['cx'], fields[0]['cy'], wait=1.5)
        ph.sh('input', 'text', './probe/no-install')
        time.sleep(0.8)
        v = ph.dump('fix_f6_typed')
        fv = [n.get('text') for n in ph.nodes(v) if (n.get('class') or '').endswith('EditText')]
        log('F6 输入回读 = ' + repr(fv))
        ph.sh('input', 'keyevent', '111')
        time.sleep(0.8)
        v2 = ph.dump('fix_f6_ready')
        go = [n for n in ph.nodes(v2) if (n.get('content-desc') or '').strip() == '安装']
        log('F6 安装按钮 = ' + repr(bool(go)))
        if go:
            ph.tap(go[0]['cx'], go[0]['cy'], wait=2.0)
            conf = ph.dump('fix_f6_confirm')
            log('F6 确认框文本 = ' + repr([t for t in spots1.texts(conf) if t][:18]))
            ph.shot('fix_f6_confirm', tag='fix')
            for _ in range(3):
                x = ph.dump('fix_f6_cancel')
                can = [n for n in ph.nodes(x) if '取消' in (n.get('content-desc') or '')
                       and n.get('clickable') == 'true']
                if not can:
                    break
                ph.tap(can[-1]['cx'], can[-1]['cy'], wait=1.0)
    except Exception as e:  # noqa: BLE001
        log('F6 EXC: ' + repr(e))

    # ---- B16：diagCompactFrames 开关 ----
    try:
        spots1.go('设置')
        spots1.settings_top()
        sw = None
        for i in range(18):
            xml = ph.dump(f'fix_b16_{i:02d}')
            cand = [n for n in ph.nodes(xml)
                    if 'diagCompactFrames' in (n.get('content-desc') or '')
                    and (n.get('class') or '').endswith('Switch')]
            if cand:
                sw = cand[0]
                break
            ph.swipe(720, 2500, 720, 1300, ms=450, wait=0.9)
        log('B16 开关节点 = ' + repr(sw['box'] if sw else None))
        if sw:
            before = sw.get('checked')
            ph.tap(sw['cx'], sw['cy'], wait=1.2)
            x2 = ph.dump('fix_b16_on')
            sw2 = [n for n in ph.nodes(x2) if 'diagCompactFrames' in (n.get('content-desc') or '')
                   and (n.get('class') or '').endswith('Switch')]
            after = sw2[0].get('checked') if sw2 else '?'
            log(f'B16 切换 checked: {before} → {after}')
            ph.shot('fix_b16_on', tag='fix')
            if sw2:
                ph.tap(sw2[0]['cx'], sw2[0]['cy'], wait=1.2)
                x3 = ph.dump('fix_b16_off')
                sw3 = [n for n in ph.nodes(x3) if 'diagCompactFrames' in (n.get('content-desc') or '')
                       and (n.get('class') or '').endswith('Switch')]
                log('B16 还原后 checked = ' + repr(sw3[0].get('checked') if sw3 else None))
    except Exception as e:  # noqa: BLE001
        log('B16 EXC: ' + repr(e))

    with open(os.path.join(ph.OUT, 'fix_f6_b16.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
