# -*- coding: utf-8 -*-
"""flash 模型限流探活 + 后台运行→停止 验收（通知 / 「已中止」文案）。"""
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
LOG = os.path.join(OUT, 'flash_probe.txt')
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
    pi.sh('screencap', '-p', '/sdcard/_fp.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_fp.png', p)
    pi.sh('rm', '/sdcard/_fp.png')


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
        for attempt in range(3):
            log('--- 探活第 %d 次 ---' % (attempt + 1))
            if not type_send(PING, 'fp%d' % attempt):
                log('输入失败'); return
            ok = False
            for i in range(10):
                time.sleep(4)
                ts = texts('fpw%d_%d' % (attempt, i))
                limited = [t for t in ts if '429' in t or '限流' in t]
                answered = [t for t in ts if t.strip() == 'OK' or t.startswith('OK')]
                stat = [t for t in ts if '$' in t or 'tok' in t]
                log('轮询%d 限流=%s 答=%s 统计=%r' % (i, bool(limited), bool(answered), stat[:1]))
                if answered:
                    ok = True
                    break
                if limited and i >= 2:
                    break
            if ok:
                log('flash 可用')
                break
            log('仍不可用，等 30s 重试')
            time.sleep(30)
        else:
            log('三次探活仍被限流 —— 后台运行验收推迟')
            shot('123_429')
            return

        # 后台运行 → 停止 → 通知 / 已中止
        if not type_send(PROMPT, 'fp_bg'):
            log('后台任务输入失败'); return
        short = None
        for i in range(15):
            time.sleep(3)
            if not open_sheet('fpr_%02d' % i):
                continue
            x = pi.dump('fpr_sheet_%02d' % i)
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
            log('未捕捉到运行中行'); return
        st_btn = [n for n in s0.find(pi.dump('fpr_stop'), '停止', clickable=True)
                  if '运行中的行右侧' not in (n.get('content-desc') or '')]
        log('停止按钮=%s（目标 %s）' % (bool(st_btn), short))
        if not st_btn:
            return
        pi.tap(st_btn[0]['cx'], st_btn[0]['cy'], wait=2.5)
        log('已点停止')
        for k in range(8):
            time.sleep(3)
            ts = texts('fpn_%d' % k)
            notif = [t for t in ts if '后台运行' in t and any(x in t for x in ('已完成', '异常', '已失效'))]
            cards = [t for t in ts if t.startswith('subagent')]
            abort = [t for t in cards if '已中止' in t]
            log('+%ds 通知=%r 工具卡=%r 已中止=%s' % ((k + 1) * 3, [n[:80] for n in notif[:1]], [c[:60] for c in cards[:1]], bool(abort)))
            if notif and cards:
                shot('124_stop_notify')
                break
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 结束 ==')


if __name__ == '__main__':
    main()
