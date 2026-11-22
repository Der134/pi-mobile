# -*- coding: utf-8 -*-
"""v1.2.47 平板端 TODO 收尾验证：① 面板新分区（费用/历史/设置）② 工具常驻开关 ③ 清理僵尸 run ④ 完成通知 + 「已中止」文案。

模型：opencode-go · deepseek-v4-flash（用户指定）。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-todo-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)
LOG = os.path.join(OUT, 'verify.txt')
WS = '/storage/emulated/0/pi agent/default'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
PROMPT = ("Start a background scout run whose task is exactly this: run the bash command "
          "sleep 90 and then reply DONE. Do not do anything else. Do not wait for it yourself.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_td.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_td.png', p)
    pi.sh('rm', '/sdcard/_td.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def open_sheet(tag):
    try:
        x = pi.dump(tag + '_pill')
    except Exception:
        return False
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if '智能体团队' in d and n.get('clickable') == 'true':
            pi.tap(n['cx'], n['cy'], wait=1.3)
            return True
    return False


def close_sheet():
    pi.sh('input', 'keyevent', '111')
    time.sleep(1.0)


def find_text(xml, needle, clickable=False):
    for n in pi.nodes(xml) if isinstance(xml, str) else pi.nodes(xml):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if needle in d and (not clickable or n.get('clickable') == 'true'):
            return n
    return None


def ensure_app():
    pi.sh('am', 'force-stop', pi.PKG)
    time.sleep(2)
    pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(7)
    pi.awake_foreground()
    s0.goto_rail('聊天')


def type_send(text, tag):
    try:
        pi.sh('ime', 'disable', IME)
        time.sleep(1.2)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump(tag + '_c')) if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 不可达'); return False
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
        pi.sh('input', 'keyevent', '123')
        for _ in range(90):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', text.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump(tag + '_t'))
               if (n.get('class') or '').endswith('EditText')]
        if not any((v or '').strip() == text for v in val):
            log('字面不符：%r' % (val[:1],)); return False
        pi.sh('input', 'keyevent', '66')
        time.sleep(2)
        return True
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        ensure_app()
        ts = texts('td0')
        log('模型 chip = %r' % ([t for t in ts if ' · ' in t and any(k in t for k in ('deepseek', 'opencode'))][:2],))

        # ① 面板新分区
        if not open_sheet('td'):
            log('面板未打开'); return
        ts = texts('td_sheet')
        log('分区标题 = %r' % ([t[:70] for t in ts if t.startswith(('后台运行', '历史委派', '子代理设置', '委派运行', '角色视图'))],))
        log('后台行（含费用） = %r' % ([t[:110] for t in ts if ' · ' in t and ('已完成' in t or '运行中' in t or '启动中' in t)][:3],))
        log('历史行 = %r' % ([t[:100] for t in ts if ('成功' in t or '失败' in t) and ' · ' in t][:3],))
        log('设置行 = %r' % ([t[:100] for t in ts if 'toolActivation' in t or 'maxActiveAsyncRuns' in t or '常驻' in t][:3],))
        shot('110_sheet_sections')

        # ② 工具常驻开关（Switch）
        x = pi.dump('td_sw')
        sw = None
        for n in pi.nodes(x):
            if (n.get('class') or '').endswith('Switch'):
                sw = n
                break
        log('Switch 节点 = %r' % ((sw['box'], sw.get('checked')) if sw else None,))
        if sw:
            pi.tap(sw['cx'], sw['cy'], wait=2.5)
            time.sleep(2)
            log('开关点击后提示 = %r' % ([t for t in texts('td_after_sw') if '配置' in t or '写入' in t][:2],))
        # 重开面板核对开关状态
        time.sleep(1)
        if open_sheet('td2'):
            x2 = pi.dump('td_sw2')
            sw2 = None
            for n in pi.nodes(x2):
                if (n.get('class') or '').endswith('Switch'):
                    sw2 = n
                    break
            log('重开后面板 Switch checked = %r' % (sw2.get('checked') if sw2 else None,))
            shot('111_sheet_switch_on')

            # ③ 清理僵尸 run：找「清理」按钮
            clean = [n for n in s0.find(x2, '清理', clickable=True)]
            log('清理按钮数 = %d' % len(clean))
            if clean:
                pi.tap(clean[0]['cx'], clean[0]['cy'], wait=1.8)
                dlg = pi.dump('td_dlg')
                log('确认弹层 = %r' % ([t[:60] for t in s0.texts(dlg) if '清理' in t or '取消' in t][:3],))
                ok = find_text(dlg, '清理', clickable=True)
                if ok:
                    pi.tap(ok['cx'], ok['cy'], wait=2.5)
                    time.sleep(2)
                    log('清理后提示 = %r' % ([t for t in texts('td_after_clean') if '已清理' in t or '失败' in t][:2],))
            close_sheet()

        # ④ 完成通知 + 「已中止」文案：起后台运行 → 中途停止
        if not type_send(PROMPT, 'td_send'):
            log('后台任务输入失败'); return
        short = None
        for i in range(15):
            time.sleep(3)
            if not open_sheet('tdr_%02d' % i):
                continue
            x = pi.dump('tdr_sheet_%02d' % i)
            for n in pi.nodes(x):
                d = (n.get('content-desc') or '') + (n.get('text') or '')
                if '启动中' in d or '运行中' in d:
                    sid = d.split('·')[0].strip()[:8]
                    if sid and len(sid) == 8:
                        short = sid
                        break
            log('找运行中 尝试%02d → %r' % (i, short))
            if short:
                break
            close_sheet()
        if short:
            st_btn = [n for n in s0.find(pi.dump('tdr_stop'), '停止', clickable=True)
                      if '运行中的行右侧' not in (n.get('content-desc') or '')]
            log('停止按钮 = %s' % bool(st_btn))
            if st_btn:
                pi.tap(st_btn[0]['cx'], st_btn[0]['cy'], wait=2.5)
                log('已点停止 → 等完成通知（≤15s）与工具卡文案')
                for k in range(6):
                    time.sleep(3)
                    ts = texts('td_notify_%d' % k)
                    notif = [t for t in ts if '后台运行' in t and ('已完成' in t or '异常' in t or '已失效' in t)]
                    cards = [t for t in ts if t.startswith('subagent')]
                    if notif or cards:
                        log('+%ds 通知=%r 工具卡=%r' % ((k + 1) * 3, [n[:90] for n in notif[:1]], [c[:80] for c in cards[:1]]))
                    if notif and cards:
                        break
                shot('112_after_stop_notify')
        else:
            log('未捕捉到运行中行')
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== TODO 收尾验证结束 ==')


if __name__ == '__main__':
    main()
