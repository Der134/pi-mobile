# -*- coding: utf-8 -*-
"""补验 v1.2.47 剩余两项（模型 deepseek · deepseek-flash）：
   ⑥ 后台完成主动通知（SnackBar）⑦ 「已中止」文案（工具卡不再显示失败）+ ① async 标注真机可见。"""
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
LOG = os.path.join(OUT, 'final_verify.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
PING = 'Reply OK only.'
PROMPT = ("Start a background scout run whose task is exactly this: run the bash command "
          "sleep 90 and then reply DONE. Do not do anything else. Do not wait for it yourself.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_fv.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_fv.png', p)
    pi.sh('rm', '/sdcard/_fv.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def close_sheet():
    pi.sh('input', 'keyevent', '111')
    time.sleep(1.0)


def open_sheet(tag):
    for _ in range(3):
        try:
            x = pi.dump(tag + '_pill')
        except Exception:
            time.sleep(1)
            continue
        for n in pi.nodes(x):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if '智能体团队' in d and n.get('clickable') == 'true':
                pi.tap(n['cx'], n['cy'], wait=1.3)
                return True
        time.sleep(1)
    return False


def switch_model(want='deepseek/deepseek-flash'):
    s0.goto_rail('聊天')
    x = pi.dump('fm_chip')
    chip = None
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if n.get('clickable') == 'true' and ' · ' in d and any(k in d for k in ('deepseek', 'opencode', 'minimax')):
            chip = n
            break
    if not chip:
        log('chip 未找到'); return False
    cur = (chip.get('content-desc') or chip.get('text'))[:40]
    log('当前模型 = %r' % cur)
    if want.split('/')[-1] in cur and want.split('/')[0] in cur:
        return True
    pi.tap(chip['cx'], chip['cy'], wait=2.0)
    x2 = pi.dump('fm_list')
    tgt = None
    for n in pi.nodes(x2):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if d.startswith(want):
            tgt = n
            break
    if not tgt:
        log('列表无 %s' % want)
        close_sheet()
        return False
    pi.tap(tgt['cx'], tgt['cy'], wait=2.5)
    time.sleep(1.5)
    ts = texts('fm_after')
    log('切换后 = %r' % ([t for t in ts if ' · ' in t and any(k in t for k in ('deepseek', 'opencode'))][:2],))
    return True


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
        if not switch_model():
            log('模型切换失败'); return
        if not type_send(PING, 'ping'):
            log('探活输入失败'); return
        ok = False
        for i in range(10):
            time.sleep(4)
            ts = texts('ping_%d' % i)
            if any(t.strip().startswith('OK') for t in ts):
                ok = True
                log('deepseek-flash 可用（第 %d 轮）' % i)
                break
            if any('429' in t or '限流' in t for t in ts):
                log('仍限流'); break
        if not ok:
            log('探活未通过 —— 终止'); shot('130_ping_fail'); return

        # 后台运行 → 停止
        if not type_send(PROMPT, 'bg'):
            log('后台任务输入失败'); return
        short = None
        for i in range(15):
            time.sleep(3)
            if not open_sheet('bgr_%02d' % i):
                continue
            x = pi.dump('bgr_sheet_%02d' % i)
            for n in pi.nodes(x):
                d = (n.get('content-desc') or '') + (n.get('text') or '')
                if '启动中' in d or '运行中' in d:
                    sid = d.split('·')[0].strip()[:8]
                    if len(sid) == 8 and all(c in '0123456789abcdef' for c in sid):
                        short = sid
                        break
            log('找运行中 尝试%02d → %r' % (i, short))
            if short:
                break
            close_sheet()
        if not short:
            log('未捕捉到运行中行'); shot('131_no_running'); return
        shot('132_running_row')
        st = [n for n in s0.find(pi.dump('bgr_stop'), '停止', clickable=True)
              if '运行中的行右侧' not in (n.get('content-desc') or '')]
        log('停止按钮=%s（目标 %s）' % (bool(st), short))
        if not st:
            return
        pi.tap(st[0]['cx'], st[0]['cy'], wait=2.5)
        log('已点停止 @%s' % time.strftime('%H:%M:%S'))
        got_notify = got_abort = got_label = False
        for k in range(10):
            time.sleep(3)
            ts = texts('fin_%d' % k)
            notif = [t for t in ts if '后台运行' in t and any(x in t for x in ('已完成', '异常', '已失效'))]
            cards = [t for t in ts if t.startswith('subagent')]
            abort = [t for t in cards if '已中止' in t]
            label = [t for t in ts if 'async（后台运行）' in t]
            if notif:
                got_notify = True
            if abort:
                got_abort = True
            if label:
                got_label = True
            log('+%ds 通知=%r 工具卡=%r 已中止=%s async标注=%s' % (
                (k + 1) * 3, [n[:70] for n in notif[:1]], [c[:50] for c in cards[:1]], bool(abort), bool(label)))
            if got_notify and got_abort:
                break
        # 开面板核对 async 标注（在委派运行行里）
        if open_sheet('fin_sheet'):
            ts = texts('fin_sheet_t')
            label = [t for t in ts if 'async（后台运行）' in t]
            log('面板内 async 标注 = %r' % ([l[:90] for l in label[:1]],))
            shot('133_final_sheet')
            close_sheet()
        log('结果：通知=%s 已中止=%s async标注=%s' % (got_notify, got_abort, got_label))
        shot('134_final')
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 补验结束 ==')


if __name__ == '__main__':
    main()
