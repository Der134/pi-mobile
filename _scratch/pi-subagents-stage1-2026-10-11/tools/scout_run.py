# -*- coding: utf-8 -*-
"""阶段 1-c：真实 scout 委派（唯一计费步骤）。取证：工具卡 / 子代理结果 / 成本增量。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage1-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'scout.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
PROMPT = ("Call the subagent tool now. Use agent scout and set async to false. "
          "Task: inspect ./scout-fixture in read only mode. Read at most 3 files. "
          "Report each file MARKER string. Answer under 80 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s1c.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s1c.png', p)
    pi.sh('rm', '/sdcard/_s1c.png')
    return p


def texts(tag):
    return s0.texts(pi.dump(tag))


def stats(tag):
    ts = texts(tag)
    return [t for t in ts if ('$' in t or '上下文' in t or 'tok' in t or '轮' in t or '条' in t)][:8]


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    ok_ime = False
    try:
        # 关键配方：IME 反复开关后 Flutter 输入连接会失效 ⇒ 必须 force-stop 重拉，再禁当前 IME
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
        pi.sh('ime', 'disable', IME)
        ok_ime = True
        time.sleep(1.5)
        s0.goto_rail('聊天')
        log('发送前统计 = %r' % (stats('sc_before'),))

        comp = [n for n in pi.nodes(pi.dump('sc_chat'))
                if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 未找到'); return
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(80):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        time.sleep(0.4)
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.8)
        val = [n.get('text') for n in pi.nodes(pi.dump('sc_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('composer 值长度 = %r（前 80 = %r）' % ([len(v or '') for v in val],
                                                [(v or '')[:80] for v in val]))
        if not any((v or '').strip() == PROMPT for v in val):
            log('输入非字面，终止'); return
        pi.sh('input', 'keyevent', '66')
        time.sleep(3)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False
        log('已发送；IME 提前恢复')

        for i in range(60):
            time.sleep(10)
            ts = texts('sc_run_%02d' % i)
            joined = ' | '.join(ts)
            tools = [t for t in ts if any(k in t.lower() for k in ('scout', 'subagent', 'tool', 'read', 'bash'))]
            marks = [t for t in ts if 'SCOUT-MARKER' in t]
            st = stats('sc_stat_%02d' % i)
            log('轮询%02d 工具/标记: %r 统计: %r' % (i, [t[:120] for t in (tools[-2:] + marks[:2])], st[:5]))
            if marks:
                log('★ 收到 scout 结果（含标记串）')
                break
            if i == 8:
                shot('06_scout_running')
            if any('该输入已由扩展处理' in t for t in ts):
                log('⚠ 被判定为扩展处理（未起模型）')
                break
        shot('07_scout_result')
        ts = texts('sc_final')
        log('最终统计 = %r' % (stats('sc_final_stat'),))
        tail = [t for t in ts if len(t) > 40][-6:]
        for t in tail:
            log('  文本: ' + t[:500].replace('\n', ' / '))
        marks = [t for t in ts if 'SCOUT-MARKER' in t]
        log('最终标记命中 = %r' % ([m[:200] for m in marks[:2]],))
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
    log('== stage1-c 结束 ==')


if __name__ == '__main__':
    main()
