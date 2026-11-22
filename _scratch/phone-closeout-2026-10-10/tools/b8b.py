"""B8 第二轮：引擎启动态复测扩展夹具（ISSUE-065 清除语义 + 停引擎清空落点）。

改进点（相对 b8.py）：
  * 先确保引擎**由脚本启动并等到「运行中」**，再发 /uidemo2；
  * 用 `dumpsys input_method` 判定 IME，出现时用 ESC 收起（禁用 BACK —— AGENTS §5.3 ①）；
  * 全程断言前台包名；每步截图；失败也留证并继续到清理点。

零 token：`/uidemo2` 是扩展命令，不调模型。
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

NAV = {'引擎': (180, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}
CMD = os.environ.get('B8B_CMD', '/uidemo2')
L = []


def log(m):
    L.append(str(m))
    ph.log('[b8b] ' + str(m))


def texts(xml):
    out = []
    for n in ph.nodes(xml):
        t = ((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
        if t:
            out.append(t)
    return out


def find_text(xml, *keys):
    return [t for t in texts(xml) if all(k in t for k in keys)]


def ime_shown():
    o = ph.sh('dumpsys', 'input_method')
    return 'mInputShown=true' in o


def hide_ime(tag):
    if not ime_shown():
        return True
    ph.sh('input', 'keyevent', '111')          # ESC（非 BACK）
    time.sleep(1.0)
    if not ime_shown():
        return True
    ph.tap(720, 700, wait=1.0)                  # 点聊天列表空白
    if not ime_shown():
        return True
    ph.swipe(720, 2200, 720, 2600, ms=300, wait=1.0)
    ok = not ime_shown()
    log(f'{tag}: IME 收起={ok}')
    return ok


def goto(page):
    sweep.reset_to_home()
    ph.tap(*NAV[page], wait=2.0)
    return ph.dump('b8b_nav_' + page)


def start_engine():
    xml = goto('引擎')
    for _ in range(3):                     # 引擎页可能停在旧滚动位置 → 先回顶
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.4)
    xml = ph.dump('b8b_engine_top')
    if find_text(xml, '运行中'):
        log('引擎已在运行')
        return True
    hits = [n for n in ph.nodes(xml) if '启动引擎' in (n.get('content-desc') or '')]
    if not hits:
        raise SystemExit('B8B-FAIL: 启动引擎按钮未找到')
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    for _ in range(30):
        time.sleep(2)
        xml = ph.dump('b8b_engine_wait')
        if find_text(xml, '运行中'):
            log('引擎已启动（运行中）')
            return True
    log('B8B: 引擎 60s 未达运行中')
    ph.shot('b8b_engine_notrunning', tag='b8b')
    return False


def engine_card(tag):
    xml = goto('引擎')
    card = find_text(xml, '扩展') + find_text(xml, 'TITLE-MARKER') + \
        find_text(xml, 'W1-line') + find_text(xml, 'K1-状态') + find_text(xml, 'uidemo2')
    hero = find_text(xml, '前台 Service')
    ph.shot(tag, tag='b8b')
    return card, hero


def run_uidemo():
    xml = goto('聊天')
    comp = [n for n in ph.nodes(xml) if (n.get('class') or '').endswith('EditText')]
    if not comp:
        raise SystemExit('B8B-FAIL: composer 未找到')
    ph.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
    ph.sh('input', 'text', CMD)
    xml2 = ph.dump('b8b_typed')
    log('输入框回读 = ' + repr([n.get('text') for n in ph.nodes(xml2)
                                if (n.get('class') or '').endswith('EditText')]))
    ph.sh('input', 'keyevent', '66')            # Enter 发送
    # 立即切回引擎页（夹具 4s 后才弹对话框；对话框是根模态，切换窗口期只有这几秒）
    hide_ime('after-send')
    xml3 = goto('引擎')
    time.sleep(1.0)
    return xml3


def engine_card_no_nav(tag):
    xml = ph.dump(tag)
    card = find_text(xml, '扩展') + find_text(xml, 'TITLE-MARKER') + \
        find_text(xml, 'W1-line') + find_text(xml, 'K1-状态') + find_text(xml, 'uidemo2')
    hero = find_text(xml, '前台 Service')
    ph.shot(tag, tag='b8b')
    return card, hero


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('b8b-start')

    if not start_engine():
        log('⇒ 引擎未能启动，终止后续写入类步骤（保留证据）')
    else:
        # 等扩展命令被 pi 加载（get_commands 刷新）
        time.sleep(3)
        run_uidemo()

        # confirm 对话框：夹具 4s 后弹出（此时已在引擎页，对话框为根模态）
        dlg = None
        for i in range(12):
            xml = ph.dump(f'b8b_dlg_{i:02d}')
            hits = [n for n in ph.nodes(xml) if 'uidemo2 confirm' in (n.get('content-desc') or '')]
            if hits:
                dlg = (i, xml)
                break
            time.sleep(1.5)
        log('confirm 对话框命中 = ' + repr(bool(dlg)))
        if dlg:
            ph.shot('b8b_02_confirm_dialog', tag='b8b')
            card_written, _ = engine_card_no_nav('b8b_03_card_written')
            log('写入后引擎卡 = ' + repr(card_written))
            cancel = [n for n in ph.nodes(dlg[1]) if (n.get('content-desc') or '').strip() == '取消']
            log('取消按钮命中 = ' + repr(bool(cancel)))
            if cancel:
                ph.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
            time.sleep(5)
            card_clear, _ = engine_card_no_nav('b8b_04_card_cleared')
            log('清除后引擎卡 = ' + repr(card_clear))

        # 停引擎 → 落点清空
        xml = goto('引擎')
        stop = [n for n in ph.nodes(xml) if '停止引擎' in (n.get('content-desc') or '')]
        log('停止引擎按钮命中 = ' + repr(bool(stop)))
        if stop:
            ph.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
            conf = [n for n in ph.nodes(ph.dump('b8b_stop_confirm'))
                    if (n.get('content-desc') or '').strip() in ('停止', '确定')]
            if conf:
                ph.tap(conf[0]['cx'], conf[0]['cy'], wait=2.0)
            time.sleep(4)
        xml2 = goto('引擎')
        after = find_text(xml2, 'uidemo2') + find_text(xml2, 'W1-line') + find_text(xml2, 'TITLE-MARKER')
        log('停引擎后引擎卡残留 = ' + repr(after))
        ph.shot('b8b_05_engine_stopped', tag='b8b')

        # 恢复引擎（清理另走 b8_cleanup.py）
        start = [n for n in ph.nodes(xml2) if '启动引擎' in (n.get('content-desc') or '')]
        if start:
            ph.tap(start[0]['cx'], start[0]['cy'], wait=2.0)
        log('引擎恢复启动命中 = ' + repr(bool(start)))

    with open(os.path.join(ph.OUT, 'b8b.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
