# -*- coding: utf-8 -*-
"""阶段 1-d（v1.2.38 / assetVersion 9）：重装资产 → 起引擎 → 真实 scout（async:false）→ 取证。"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage1-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'v38_scout.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
FIXTURE = r'F:\workspace\pi-mobile\pipocket\fixtures\uidemo2.ts'   # 占位不用
FX_DIR = '/storage/emulated/0/pi agent/default/scout-fixture'
PROMPT = ("Call the subagent tool now. Use agent scout and set async to false. "
          "Task: inspect ./scout-fixture in read only mode. Read at most 3 files. "
          "Report each file MARKER string. Answer under 80 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s1d.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s1d.png', p)
    pi.sh('rm', '/sdcard/_s1d.png')
    return p


def texts(tag):
    return s0.texts(pi.dump(tag))


def stats(tag):
    return [t for t in texts(tag) if ('$' in t or '上下文' in t or 'tok' in t or '轮' in t)][:6]


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    ok_ime = False
    try:
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()

        # 1) 重装资产（assetVersion 8 → 9）
        s0.goto_rail('引擎')
        x = pi.dump('v_engine')
        hero = None
        for n in pi.nodes(x):
            if '前台 Service' in (n.get('content-desc') or ''):
                hero = n
                break
        banner = [t for t in s0.texts(x) if '引擎资产已过期' in t]
        log('重装前：banner=%r' % (banner[:1],))
        if hero:
            x1, y1, x2, y2 = hero['box']
            pi.tap(x2 - 170, (y1 + y2) // 2, wait=2.0)
        done = False
        for i in range(90):
            time.sleep(2)
            ts = texts('v_asset_%03d' % i)
            still = [t for t in ts if '引擎资产已过期' in t]
            msg = [t for t in ts if ('重装中' in t or '解压中' in t or '已解压' in t
                                     or '安装完成' in t or t.startswith('失败'))]
            if i % 5 == 0 or msg:
                log('轮询%02d banner=%s msg=%r' % (i, bool(still), [m[:60] for m in msg[:1]]))
            if msg and ('安装完成' in msg[0] or msg[0].startswith('失败')):
                done = '安装完成' in msg[0]
                break
            if not still and i >= 3:
                done = True
                break
        log('资产重装 = %s' % done)
        shot('30_v38_asset_done')

        # 2) 起引擎
        x = pi.dump('v_start')
        b = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        running = False
        for i in range(60):
            time.sleep(2)
            ts = texts('v_run_%03d' % i)
            if any('运行中' in t and '前台 Service' in t for t in ts):
                running = True
                break
            if any('引擎异常' in t for t in ts):
                log('引擎异常 = %r' % ([t[:160] for t in ts if '引擎异常' in t][:1],))
                break
        log('引擎运行中 = %s' % running)
        card = [t for t in texts('v_card') if '扩展' in t and '×' in t]
        log('扩展卡 = %r' % ([c[:180] for c in card[:1]],))
        shot('31_v38_engine_running')
        if not running:
            return

        # 3) 推夹具 + 输入 prompt（重拉后禁 IME 配方）
        pi.sh('mkdir', '-p', FX_DIR)
        tmp = os.path.join(os.environ.get('TEMP', '.'), 'scoutfx')
        for f in ('a.js', 'b.md', 'c.py'):
            subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', os.path.join(tmp, f), FX_DIR + '/' + f],
                           capture_output=True, timeout=60)
        log('夹具已推')

        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
        pi.sh('ime', 'disable', IME)
        ok_ime = True
        time.sleep(1.5)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('v_chat'))
                if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 未找到'); return
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.8)
        val = [n.get('text') for n in pi.nodes(pi.dump('v_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('composer len = %r' % ([len(v or '') for v in val],))
        if not any((v or '').strip() == PROMPT for v in val):
            log('输入非字面，终止'); return
        log('发送前统计 = %r' % (stats('v_before'),))
        pi.sh('input', 'keyevent', '66')
        time.sleep(3)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False

        # 4) 轮询结果
        marks = []
        for i in range(40):
            time.sleep(10)
            ts = texts('v_scout_%03d' % i)
            marks = [t for t in ts if 'SCOUT-MARKER' in t]
            tool = [t for t in ts if ('subagent' in t.lower() and ('成功' in t or '失败' in t))]
            log('轮询%02d tool=%r marks=%d 统计=%r' % (i, [t[:110] for t in tool[:2]], len(marks), stats('v_st_%03d' % i)[:3]))
            if marks:
                break
        shot('32_v38_scout_result')
        ts = texts('v_final')
        log('最终统计 = %r' % (stats('v_final_stat'),))
        tool_cards = [t for t in ts if 'subagent' in t.lower() and ('成功' in t or '失败' in t)]
        log('工具卡 = %r' % ([t[:160] for t in tool_cards[:2]],))
        log('标记命中 = %r' % ([m[:160] for m in marks[:3]],))
        body = [t for t in ts if len(t) > 60][-5:]
        for t in body:
            log('  文本: ' + t[:400].replace('\n', ' / '))

        # 5) 清理夹具
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm', '-rf', FX_DIR],
                       capture_output=True, timeout=60)
        log('夹具已删')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
    log('== v38 scout 结束 ==')


if __name__ == '__main__':
    main()
