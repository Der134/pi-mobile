"""B8 手机侧残余三项（ISSUE-065 / ISSUE-066）。

① ISSUE-066：设置页「安装扩展 / 技能包」对话框 helper **不得**出现 `npm:@foo/bar`（逐字断言）。
② ISSUE-065：扩展 `setStatus/setWidget(undefined)` 的**清除语义**（两行消失）——用 `fixtures/uidemo2.ts`（零 token）。
③ ISSUE-065：**停引擎清空落点** —— 停引擎后引擎页扩展卡不再残留 status/widget 行。

纪律：夹具用完即删；扩展登记用完即撤；零计费（`/uidemo2` 是扩展命令，不调模型）。
"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

NAV = {'引擎': (180, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}
ADB = ph.ADB
FIXTURE = os.path.join(ph.ROOT, r'pipocket\fixtures\uidemo2.ts')
REMOTE_DIR = '/sdcard/Download/pipocket-ext'
REMOTE = REMOTE_DIR + '/uidemo2.ts'
L = []


def log(m):
    L.append(str(m))
    ph.log('[b8] ' + str(m))


def push(*args):
    return subprocess.run([ADB, '-s', ph.SERIAL, *args], capture_output=True, timeout=180)


def texts(xml):
    out = []
    for n in ph.nodes(xml):
        t = ((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
        if t:
            out.append(t)
    return out


def find_text(xml, *keys):
    return [t for t in texts(xml) if all(k in t for k in keys)]


def scroll_find(keys, tag, tries=14):
    xml = ''
    for i in range(tries):
        xml = ph.dump(f'{tag}_{i:02d}')
        hits = [n for n in ph.nodes(xml) if all(k in (n.get('content-desc') or '') for k in keys)]
        if hits:
            return hits[0], xml
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    return None, xml


# ---------------------------------------------------------------- ① helper 断言
def check_helper():
    ph.tap(*NAV['设置'], wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    # 精确匹配可点「安装」按钮：长 desc 的容器（含“安装”字样的说明）会先于按钮命中，
    # 用 scroll_find 的宽松子串会把搜索提前停住（首跑 B8-FAIL 实测）。
    btn = []
    for i in range(14):
        xml = ph.dump(f'b8_inst_{i:02d}')
        btn = [n for n in ph.nodes(xml)
               if (n.get('content-desc') or '').strip() == '安装' and n.get('clickable') == 'true']
        if btn:
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    if not btn:
        raise SystemExit('B8-FAIL: 安装入口未找到')
    ph.tap(btn[0]['cx'], btn[0]['cy'], wait=1.5)
    xml2 = ph.dump('b8_install_dlg')
    alltext = '\n'.join(texts(xml2))
    img = ph.shot('b8_01_install_dialog', tag='b8')
    bad = 'npm:@foo/bar' in alltext
    helper = [t for t in texts(xml2) if 'npm' in t or '可用写法' in t]
    log(f'① helper 原文 = {helper}')
    log(f'① 含 `npm:@foo/bar` = {bad}（预期 False）；nonwhite={ph.nonwhite(img)}')
    cancel = [n for n in ph.nodes(xml2) if (n.get('content-desc') or '').strip() in ('取消',)]
    if cancel:
        ph.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.2)
    return {'helper': helper, 'bad': bad}


# ---------------------------------------------------------------- 扩展登记
def register_ext():
    push('shell', f'mkdir -p {REMOTE_DIR}')
    r = push('push', FIXTURE, REMOTE)
    log(f'② 推送夹具 rc={r.returncode} → {REMOTE}')
    ph.tap(*NAV['设置'], wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    btn, xml = scroll_find(['添加扩展文件'], 'b8_ext')
    if btn is None:
        raise SystemExit('B8-FAIL: 添加扩展文件未找到')
    ph.tap(btn['cx'], btn['cy'], wait=1.5)
    xml2 = ph.dump('b8_ext_dlg')
    fields = [n for n in ph.nodes(xml2) if (n.get('class') or '').endswith('EditText')]
    if not fields:
        raise SystemExit('B8-FAIL: 扩展路径输入框未找到')
    ph.tap(fields[0]['cx'], fields[0]['cy'], wait=0.8)
    ph.sh('input', 'text', REMOTE)
    xml3 = ph.dump('b8_ext_filled')
    log(f'② 回读 = {[n.get("text") for n in ph.nodes(xml3) if (n.get("class") or "").endswith("EditText")]}')
    save = [n for n in ph.nodes(xml3) if '保存' in (n.get('content-desc') or '')]
    if not save:
        raise SystemExit('B8-FAIL: 保存未找到')
    ph.tap(save[0]['cx'], save[0]['cy'], wait=2.5)
    log('② 扩展已登记（重启引擎生效）')


def restart_engine():
    ph.tap(*NAV['引擎'], wait=2.0)
    xml = ph.dump('b8_engine')
    btn = [n for n in ph.nodes(xml) if '强制重启' in (n.get('content-desc') or '')]
    if not btn:
        raise SystemExit('B8-FAIL: 强制重启未找到')
    ph.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
    confirm = [n for n in ph.nodes(ph.dump('b8_restart_confirm'))
               if (n.get('content-desc') or '').strip() in ('重启', '确定', '强制重启')]
    if confirm:
        ph.tap(confirm[0]['cx'], confirm[0]['cy'], wait=2.0)
    for _ in range(15):
        time.sleep(2)
        xml = ph.dump('b8_engine_wait')
        if find_text(xml, '运行中'):
            break
    log('② 引擎已重启')


def run_uidemo():
    ph.tap(*NAV['聊天'], wait=2.0)
    xml = ph.dump('b8_chat')
    comp = [n for n in ph.nodes(xml) if (n.get('class') or '').endswith('EditText')]
    if not comp:
        raise SystemExit('B8-FAIL: composer 未找到')
    ph.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
    ph.sh('input', 'text', '/uidemo2')
    xml2 = ph.dump('b8_typed')
    log(f'② 输入框回读 = {[n.get("text") for n in ph.nodes(xml2) if (n.get("class") or "").endswith("EditText")]}')
    send = [n for n in ph.nodes(xml2) if '发送' in (n.get('content-desc') or '')]
    if send:
        ph.tap(send[0]['cx'], send[0]['cy'], wait=1.0)
    else:
        ph.sh('input', 'keyevent', 'KEYCODE_ENTER')
    log('② /uidemo2 已发出（扩展命令，零 token）')


def engine_card(tag):
    ph.tap(*NAV['引擎'], wait=2.0)
    xml = ph.dump(tag)
    return find_text(xml, 'uidemo2') + find_text(xml, 'TITLE-MARKER') + \
        find_text(xml, 'W1-line') + find_text(xml, 'K1-状态')


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('b8-start')

    out = {}
    out['helper'] = check_helper()

    register_ext()
    restart_engine()
    run_uidemo()
    time.sleep(6)                                  # 夹具先等 4s 再动 UI
    card_before = engine_card('b8_card_before')
    log(f'② 写入后引擎卡 = {card_before}')
    ph.shot('b8_02_card_written', tag='b8')

    # 夹具在 confirm 处等待：点「取消」后它才执行清除
    ph.tap(*NAV['聊天'], wait=1.5)
    xml = ph.dump('b8_confirm')
    cancel = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() in ('取消',)]
    log(f'② confirm 对话框取消按钮 = {bool(cancel)}')
    if cancel:
        ph.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.0)
    time.sleep(4)
    card_after = engine_card('b8_card_after')
    log(f'② 清除后引擎卡 = {card_after}')
    ph.shot('b8_03_card_cleared', tag='b8')

    # ③ 停引擎清空落点
    xml = ph.dump('b8_engine_stop')
    stop = [n for n in ph.nodes(xml) if '停止引擎' in (n.get('content-desc') or '')]
    if stop:
        ph.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
        confirm = [n for n in ph.nodes(ph.dump('b8_stop_confirm'))
                   if (n.get('content-desc') or '').strip() in ('停止', '确定')]
        if confirm:
            ph.tap(confirm[0]['cx'], confirm[0]['cy'], wait=2.0)
        time.sleep(4)
    xml2 = ph.dump('b8_after_stop')
    log(f'③ 停引擎后引擎卡残留 = {find_text(xml2, "uidemo2") + find_text(xml2, "W1-line")}')
    ph.shot('b8_04_engine_stopped', tag='b8')

    # 收尾：恢复引擎 + 撤扩展登记 + 删夹具
    start = [n for n in ph.nodes(ph.dump('b8_restart2')) if '启动引擎' in (n.get('content-desc') or '')]
    if start:
        ph.tap(start[0]['cx'], start[0]['cy'], wait=2.0)
    log(f'③ 引擎恢复启动（按钮命中={bool(start)}）')
    ph.log('[b8] 手工收尾：扩展登记与夹具见 b8_cleanup.py')

    try:
        with open(os.path.join(ph.OUT, 'b8.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(L) + '\n')
    except OSError:
        pass


if __name__ == '__main__':
    main()
