# -*- coding: utf-8 -*-
"""阶段 2 验证：项目作用域固化后，用户**不提 async** 也能前台委派成功。

- 依赖已推送的 <workspace>/.pi/agents/*.md（async: false）与 AGENTS.md 口径；
- 唯一计费步骤（约 $0.01）；取证：工具卡入参/成功位、子代理结果、成本。
"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage2-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)
LOG = os.path.join(OUT, 'verify.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
FX = '/storage/emulated/0/pi agent/default/fx2'
# 关键：提示词**不提** async（验证默认口径）
PROMPT = ("Use the scout agent to recon ./fx2 in read only mode. "
          "Report each file MARKER string. Under 80 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s2.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s2.png', p)
    pi.sh('rm', '/sdcard/_s2.png')
    return p


def texts(tag):
    last = None
    for attempt in range(4):
        try:
            return s0.texts(pi.dump('%s_r%d' % (tag, attempt)))
        except Exception as e:      # uiautomator 偶发失败：重试
            last = e
            time.sleep(3)
    log('dump 连续失败：%r' % (last,))
    return []


def stop_generation(tag):
    try:
        x = pi.dump('%s_stop' % tag)
    except Exception:
        return False
    b = s0.find(x, '停止', clickable=True)
    if not b:
        return False
    pi.tap(b[0]['cx'], b[0]['cy'], wait=2.5)
    time.sleep(2)
    return True


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')

    # 0) 夹具（两个文件，含可验证标记）
    pi.sh('mkdir', '-p', FX)
    tmp = os.path.join(os.environ.get('TEMP', '.'), 'fx2')
    os.makedirs(tmp, exist_ok=True)
    with open(os.path.join(tmp, 'one.txt'), 'w', encoding='utf-8') as f:
        f.write('FX2-MARKER-ONE-1122\nsimple fixture file\n')
    with open(os.path.join(tmp, 'two.txt'), 'w', encoding='utf-8') as f:
        f.write('FX2-MARKER-TWO-3344\nanother fixture file\n')
    for n in ('one.txt', 'two.txt'):
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', os.path.join(tmp, n), FX + '/' + n],
                       capture_output=True, timeout=60)
    log('夹具已推：' + pi.sh('ls', FX).strip().replace('\n', ', '))

    ok_ime = False
    try:
        # 1) 重拉 App（IME 配方）+ 重启引擎以加载项目设置/agents
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
        s0.goto_rail('引擎')
        x = pi.dump('s2_engine')
        stop = s0.find(x, '停止引擎', clickable=True)
        if stop:
            pi.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
            for _ in range(20):
                time.sleep(1.5)
                if any('引擎已停止' in t for t in texts('s2_stop')):
                    break
        x = pi.dump('s2_engine2')
        b = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        running = False
        for _ in range(60):
            time.sleep(2)
            ts = texts('s2_run')
            if any('运行中' in t and '前台 Service' in t for t in ts):
                running = True
                break
        card = [t for t in texts('s2_card') if '扩展' in t and '×' in t]
        log('引擎运行中 = %s；扩展卡 = %r' % (running, [c[:150] for c in card[:1]]))
        if not running:
            return

        # 2) 输入（禁 IME + 复读）
        pi.sh('ime', 'disable', IME)
        ok_ime = True
        time.sleep(1.5)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('s2_chat'))
                if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 未找到'); return
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.8)
        val = [n.get('text') for n in pi.nodes(pi.dump('s2_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('composer 字面 = %s（len=%r）' % (any((v or '').strip() == PROMPT for v in val),
                                            [len(v or '') for v in val]))
        if not any((v or '').strip() == PROMPT for v in val):
            return
        log('发送前统计 = %r' % ([t for t in texts('s2_before') if '$' in t or 'tok' in t][:4],))
        pi.sh('input', 'keyevent', '66')
        time.sleep(3)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False
        log('已发送（IME 恢复）')

        # 3) 轮询（带成本护栏：未出现 subagent 卡且步数增长就止损）
        marks, guard = [], False
        for i in range(36):
            time.sleep(10)
            ts = texts('s2_wait_%02d' % i)
            marks = [t for t in ts if 'FX2-MARKER' in t]
            tool = [t for t in ts if 'subagent' in t.lower() and ('成功' in t or '失败' in t)]
            args = [t for t in ts if '"agent"' in t or 'async' in t]
            stats = [t for t in ts if '步' in t and 'tok' in t]
            log('轮询%02d tool=%r args=%r marks=%d 统计=%r' % (
                i, [t[:90] for t in tool[:1]], [a[:150] for a in args[:1]], len(marks), stats[:1]))
            if marks:
                break
            steps = 0
            for s in stats:
                try:
                    steps = int(s.split('轮')[1].split('步')[0].replace('·', '').strip())
                except Exception:
                    steps = 0
            if i >= 6 and not tool and steps >= 4:      # ~60s 仍未委派且已跑 4+ 步 ⇒ 止损
                guard = True
                log('★ 成本护栏触发：未出现 subagent 卡且已 %d 步 ⇒ 停止生成' % steps)
                stop_generation('s2')
                break
        shot('40_stage2_result')
        ts = texts('s2_final')
        log('护栏触发 = %s' % guard)
        log('工具卡 = %r' % ([t[:160] for t in ts if 'subagent' in t.lower()][:2],))
        log('入参行 = %r' % ([t[:400] for t in ts if '"agent"' in t][:1],))
        log('标记 = %r' % ([m[:120] for m in marks[:3]],))
        log('最终统计 = %r' % ([t for t in ts if '$' in t or 'tok' in t][:4],))
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm', '-rf', '"%s"' % FX],
                       capture_output=True, timeout=60, shell=False)
        log('夹具清理：' + pi.sh('ls', '/storage/emulated/0/pi agent/default').strip().replace('\n', ', '))
    log('== 阶段2 验证结束 ==')


if __name__ == '__main__':
    main()
