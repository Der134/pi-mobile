"""写入 `uidemo2js.js` 到 extensions 列表（子页多行编辑器），并验证持久化。

步骤：设置 → 向下找 extensions 行 → 子页编辑器 → 输入路径 → 保存 →
     复读行计数 → 离开再回来复读 → force-stop 冷启动后再复读。
只写本项；不碰其它设置。
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

JS_REMOTE = '/sdcard/Download/pipocket-ext/uidemo2js.js'
L = []


def log(m):
    L.append(str(m))
    ph.log('[extm] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def goto_settings():
    for attempt in range(3):
        ph.wake_launch()
        nav = ph.dump(f'extm2_nav{attempt}')
        hits = [n for n in ph.nodes(nav) if (n.get('content-desc') or '').startswith('设置')]
        if hits:
            ph.tap(hits[0]['cx'], hits[0]['cy'], wait=3.0)
            return
        # 可能被编辑子页/对话框覆盖：force-stop 重拉（不用 BACK）
        ph.force_stop_launch()
        time.sleep(5)
    raise SystemExit('EXTM2-FAIL: 设置导航未找到（重拉 3 次仍失败）')


def find_row(prefix, tag, maxsteps=14):
    xml = ''
    for i in range(maxsteps):
        xml = ph.dump(f'{tag}_{i:02d}')
        rows = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').startswith(prefix)]
        if rows:
            return rows[0], xml
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    return None, xml


def open_editor():
    goto_settings()
    row, _ = find_row('extensions（本地扩展路径）', 'extm2_set')
    if not row:
        raise SystemExit('EXTM2-FAIL: extensions 行未找到')
    log('行原文 = ' + repr((row.get('content-desc') or '').replace('\n', '/')))
    ph.tap(row['cx'], row['cy'], wait=2.0)
    return ph.dump('extm2_editor')


def read_editor(xml):
    return [n.get('text') for n in ph.nodes(xml) if (n.get('class') or '').endswith('EditText')]


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('extm2-start')

    xml = open_editor()
    before = read_editor(xml)
    log('编辑器原值 = ' + repr(before))
    fields = [n for n in ph.nodes(xml) if (n.get('class') or '').endswith('EditText')]
    if not fields:
        raise SystemExit('EXTM2-FAIL: 编辑器 EditText 未找到')
    f = fields[0]
    ph.tap(f['cx'], f['cy'], wait=1.0)
    # 清空（全选删除）+ 输入路径
    ph.sh('input', 'keyevent', 'KEYCODE_MOVE_END')
    for _ in range(160):
        ph.sh('input', 'keyevent', 'KEYCODE_DEL')
    ph.sh('input', 'text', JS_REMOTE)
    xml2 = ph.dump('extm2_typed')
    log('输入后 = ' + repr(read_editor(xml2)))
    # 收起键盘（ESC），再保存
    ph.sh('input', 'keyevent', '111')
    time.sleep(1.0)
    save = [n for n in ph.nodes(ph.dump('extm2_save')) if (n.get('content-desc') or '').strip() == '保存']
    log('保存按钮命中 = ' + repr(bool(save)))
    if not save:
        raise SystemExit('EXTM2-FAIL: 保存按钮未找到')
    ph.tap(save[0]['cx'], save[0]['cy'], wait=2.0)

    # 复读：离开设置再回来
    goto_settings()
    row2, _ = find_row('extensions（本地扩展路径）', 'extm2_set2')
    log('保存后行原文 = ' + repr((row2.get('content-desc') or '').replace('\n', '/') if row2 else None))

    # 冷启动后再复读
    ph.force_stop_launch()
    time.sleep(5)
    goto_settings()
    row3, _ = find_row('extensions（本地扩展路径）', 'extm2_set3')
    log('冷启动后行原文 = ' + repr((row3.get('content-desc') or '').replace('\n', '/') if row3 else None))

    with open(os.path.join(ph.OUT, 'extm2.txt'), 'w', encoding='utf-8') as fp:
        fp.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
