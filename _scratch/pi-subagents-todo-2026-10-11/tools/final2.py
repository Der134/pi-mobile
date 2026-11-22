# -*- coding: utf-8 -*-
"""v1.2.48 补验：① async 标注真机可见（前置）⑤ 「已中止」文案（前台运行 + 停止本轮生成）。模型 deepseek · deepseek-flash。"""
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
LOG = os.path.join(OUT, 'final2.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
BG = ("Start a background scout run whose task is exactly this: run the bash command "
      "sleep 60 and then reply DONE. Do not wait for it yourself.")
FG = "Run the bash command sleep 60 and then reply DONE. Do not do anything else."


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_f2.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_f2.png', p)
    pi.sh('rm', '/sdcard/_f2.png')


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
    x = pi.dump('s_chip')
    chip = None
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if n.get('clickable') == 'true' and ' · ' in d and any(k in d for k in ('deepseek', 'opencode', 'minimax')):
            chip = n
            break
    if not chip:
        return False
    cur = (chip.get('content-desc') or chip.get('text'))[:40]
    log('当前模型 = %r' % cur)
    if want.split('/')[-1] in cur:
        return True
    pi.tap(chip['cx'], chip['cy'], wait=2.0)
    x2 = pi.dump('s_list')
    for n in pi.nodes(x2):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if d.startswith(want):
            pi.tap(n['cx'], n['cy'], wait=2.5)
            time.sleep(1.5)
            log('切换后 = %r' % ([t for t in texts('s_after') if ' · ' in t and 'deepseek' in t][:1],))
            return True
    close_sheet()
    return False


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
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        log('模型就绪 = %s' % switch_model())

        # ① async 标注（后台运行 ⇒ 委派行应显示 async（后台运行））
        if not type_send(BG, 'lbl'):
            log('后台任务输入失败'); return
        lab = None
        for i in range(12):
            time.sleep(3)
            if not open_sheet('lbl_%02d' % i):
                continue
            ts = texts('lbl_sheet_%02d' % i)
            lab = [t for t in ts if 'async（后台运行）' in t]
            rows = [t[:100] for t in ts if t.startswith('scout')]
            log('标注尝试%02d = %r 行=%r' % (i, [x[:120] for x in lab[:1]], rows[:1]))
            if lab:
                shot('140_async_label')
                if rows:
                    log('委派行 = %r' % rows[0])
                break
            close_sheet()
        log('① async 标注可见 = %s' % bool(lab))
        close_sheet()

        # ⑤ 前台运行 → 停止本轮生成 ⇒ 工具卡显示「已中止」
        if not type_send(FG, 'ab'):
            log('前台任务输入失败'); return
        running = False
        for i in range(12):
            time.sleep(3)
            ts = texts('ab_%02d' % i)
            cards = [t for t in ts if t.startswith('bash')]
            log('前台轮询%02d 工具卡=%r' % (i, [c[:60] for c in cards[:1]]))
            if cards:
                running = True
                break
        if not running:
            log('未出现 bash 工具卡'); shot('141_no_card'); return
        # 面板级「停止本轮生成」
        if open_sheet('ab_stop'):
            ts = texts('ab_sheet')
            log('本轮状态行 = %r' % ([t[:40] for t in ts if '本轮' in t][:1],))
            btn = s0.find(pi.dump('ab_sheet2'), '停止本轮生成', clickable=True)
            log('停止本轮生成按钮 = %s' % bool(btn))
            if btn:
                pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.5)
                log('已点停止本轮生成')
        got = False
        for k in range(8):
            time.sleep(3)
            ts = texts('ab_after_%d' % k)
            cards = [t for t in ts if t.startswith('bash') or t.startswith('subagent')]
            abort = [c for c in cards if '已中止' in c]
            fail = [c for c in cards if '失败' in c]
            log('+%ds 卡片=%r 已中止=%s 失败=%s' % ((k + 1) * 3,
                [c[:60] for c in cards[:1]], bool(abort), bool(fail)))
            if abort:
                got = True
                shot('142_aborted_label')
                break
        log('⑤ 已中止文案 = %s' % got)
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 补验 2 结束 ==')


if __name__ == '__main__':
    main()
