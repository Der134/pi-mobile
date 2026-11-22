"""B8 换装夹具：撤 `uidemo2.ts`（jiti 缺包 → 引擎崩溃）→ 改登记 `uidemo2js.js`。

只改「扩展文件」登记的路径项；不动其它设置。
"""
import subprocess
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

NAV = {'引擎': (180, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}
JS_LOCAL = os.path.join(ph.OUT, 'fixtures', 'uidemo2js.js')
REMOTE_DIR = '/sdcard/Download/pipocket-ext'
JS_REMOTE = REMOTE_DIR + '/uidemo2js.js'
L = []


def log(m):
    L.append(str(m))
    ph.log('[swap] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def settings_top():
    sweep.reset_to_home()
    ph.tap(*NAV['设置'], wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    return ph.dump('swap_set_0')


def find_ext_row(key, tries=14):
    xml = settings_top()
    for i in range(tries):
        hits = [n for n in ph.nodes(xml) if key in (n.get('text') or '')]
        if hits:
            return hits[0], xml
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
        xml = ph.dump(f'swap_set_{i+1:02d}')
    return None, xml


def remove_ext(key):
    row, xml = find_ext_row(key)
    if row is None:
        log(f'未找到扩展行 {key}（可能已撤）')
        return True
    y1, y2 = row['box'][1], row['box'][3]
    cands = [n for n in ph.nodes(xml) if n.get('clickable') == 'true'
             and not (n.get('content-desc') or '') and not (n.get('text') or '')
             and y1 <= n['cy'] <= y2 and n['cx'] > 900]
    log(f'{key} 行 y=[{y1},{y2}] 删除键候选={[n["box"] for n in cands]}')
    if not cands:
        return False
    ph.tap(cands[-1]['cx'], cands[-1]['cy'], wait=1.5)
    x2 = ph.dump('swap_del_confirm')
    conf = [n for n in ph.nodes(x2) if (n.get('content-desc') or '').strip() in ('删除', '确定', '移除')]
    log(f'删除确认按钮={bool(conf)}')
    if conf:
        ph.tap(conf[0]['cx'], conf[0]['cy'], wait=1.5)
    x3 = ph.dump('swap_after_del')
    gone = not any(key in (n.get('text') or '') for n in ph.nodes(x3))
    log(f'{key} 已撤 = {gone}')
    return gone


def add_ext(remote):
    _, xml = find_ext_row('添加扩展文件', tries=14)
    hits = [n for n in ph.nodes(xml) if '添加扩展文件' in (n.get('content-desc') or '')]
    if not hits:
        log('「添加扩展文件」未找到')
        return False
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=1.5)
    xml2 = ph.dump('swap_add_dlg')
    fields = [n for n in ph.nodes(xml2) if (n.get('class') or '').endswith('EditText')]
    if not fields:
        log('扩展路径输入框未找到')
        return False
    ph.tap(fields[0]['cx'], fields[0]['cy'], wait=0.8)
    ph.sh('input', 'text', remote)
    xml3 = ph.dump('swap_add_filled')
    log('回读 = ' + repr([n.get('text') for n in ph.nodes(xml3)
                          if (n.get('class') or '').endswith('EditText')]))
    # 收起键盘（ESC；禁用 BACK）
    ph.sh('input', 'keyevent', '111')
    time.sleep(0.8)
    xml3 = ph.dump('swap_add_filled2')
    save = [n for n in ph.nodes(xml3) if '保存' in (n.get('content-desc') or '')]
    if not save:
        log('保存按钮未找到')
        return False
    ph.tap(save[0]['cx'], save[0]['cy'], wait=2.0)
    return True


def restart_engine():
    xml = ph.dump('swap_engine')
    if find_ok(xml):
        log('引擎已在运行')
        return True
    hits = [n for n in ph.nodes(xml) if '启动引擎' in (n.get('content-desc') or '')]
    if not hits:
        log('启动引擎未找到')
        return False
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    for _ in range(45):
        time.sleep(2)
        xml = ph.dump('swap_engine_wait')
        if find_ok(xml):
            log('引擎已启动（运行中）')
            return True
    log('引擎 90s 未达运行中')
    ph.shot('swap_engine_fail', tag='swap')
    return False


def find_ok(xml):
    return any('运行中' in t and '前台 Service' in t for t in texts(xml))


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('swap-start')

    subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'mkdir', '-p', REMOTE_DIR],
                   capture_output=True, timeout=60)
    r = subprocess.run([ph.ADB, '-s', ph.SERIAL, 'push', JS_LOCAL, JS_REMOTE],
                       capture_output=True, timeout=120)
    log(f'推送 {JS_REMOTE} rc={r.returncode}')

    ok_rm = remove_ext('uidemo2.ts')
    ok_add = add_ext(JS_REMOTE)
    log(f'换装：撤 ts={ok_rm} 加 js={ok_add}')

    sweep.reset_to_home()
    ph.tap(*NAV['引擎'], wait=2.0)
    ok_eng = restart_engine()
    xml = ph.dump('swap_engine_final')
    card = [t for t in texts(xml) if '扩展' in t]
    log('引擎卡 = ' + repr(card))

    with open(os.path.join(ph.OUT, 'swap.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
