# -*- coding: utf-8 -*-
"""阶段 3 验证：真实委派一次 → 打开团队页 → 校验「委派运行 / 结果 / 成本」三面。

依赖：v1.2.39 已装（团队页新增运行视图）；唯一计费步骤（约 $0.01）。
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

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage3-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)
LOG = os.path.join(OUT, 'verify.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
FX = '/storage/emulated/0/pi agent/default/fx3'
PROMPT = ("Use the scout agent to recon ./fx3 in read only mode. "
          "Report each file MARKER string. Under 60 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s3.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s3.png', p)
    pi.sh('rm', '/sdcard/_s3.png')
    return p


def texts(tag):
    for attempt in range(4):
        try:
            return s0.texts(pi.dump('%s_r%d' % (tag, attempt)))
        except Exception:
            time.sleep(3)
    log('dump 连续失败：%s' % tag)
    return []


def stop_generation(tag):
    try:
        b = s0.find(pi.dump(tag + '_stop'), '停止', clickable=True)
    except Exception:
        return False
    if not b:
        return False
    pi.tap(b[0]['cx'], b[0]['cy'], wait=2.5)
    time.sleep(2)
    return True


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')

    # 夹具
    pi.sh('mkdir', '-p', FX)
    tmp = os.path.join(os.environ.get('TEMP', '.'), 'fx3')
    os.makedirs(tmp, exist_ok=True)
    for n, body in (('alpha.txt', 'FX3-MARKER-ALPHA-7788\n'), ('beta.txt', 'FX3-MARKER-BETA-9900\n')):
        with open(os.path.join(tmp, n), 'w', encoding='utf-8') as f:
            f.write(body)
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', os.path.join(tmp, n), FX + '/' + n],
                       capture_output=True, timeout=60)
    log('夹具 = ' + pi.sh('ls', FX).strip().replace('\n', ', '))

    ok_ime = False
    try:
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
        pi.sh('ime', 'disable', IME)
        ok_ime = True
        time.sleep(1.5)

        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('v3_chat'))
                if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 未找到'); return
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.8)
        val = [n.get('text') for n in pi.nodes(pi.dump('v3_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('composer 字面 = %s' % any((v or '').strip() == PROMPT for v in val))
        if not any((v or '').strip() == PROMPT for v in val):
            return
        pi.sh('input', 'keyevent', '66')
        time.sleep(3)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False
        log('已发送（IME 恢复）')

        # 轮询：等 subagent 卡成功 + 标记（带成本护栏）
        done = False
        for i in range(30):
            time.sleep(10)
            ts = texts('v3_wait_%02d' % i)
            tool = [t for t in ts if 'subagent' in t.lower() and ('成功' in t or '失败' in t)]
            marks = [t for t in ts if 'FX3-MARKER' in t]
            stats = [t for t in ts if '步' in t and 'tok' in t]
            log('轮询%02d tool=%r marks=%d %r' % (i, [t[:80] for t in tool[:1]], len(marks), stats[:1]))
            if marks and tool:
                done = True
                break
            steps = 0
            for s in stats:
                try:
                    steps = int(s.split('轮')[1].split('步')[0].replace('·', '').strip())
                except Exception:
                    steps = 0
            if i >= 6 and not tool and steps >= 4:
                log('★ 护栏：未委派且 %d 步 ⇒ 停止' % steps)
                stop_generation('v3')
                break
        log('委派成功 = %s' % done)
        ts = texts('v3_after')
        log('工具卡 = %r' % ([t[:120] for t in ts if 'subagent' in t.lower()][:1],))
        log('标记 = %r' % ([m[:80] for m in ts if 'FX3-MARKER' in m][:3],))
        log('统计条 = %r' % ([t for t in ts if '$' in t or 'tok' in t][:3],))
        shot('50_after_run')

        # 打开团队页（聊天页头部的「智能体团队」胶囊）
        pill = None
        for _ in range(3):
            x = pi.dump('v3_pill')
            for n in pi.nodes(x):
                d = (n.get('content-desc') or '') + (n.get('text') or '')
                if '智能体团队' in d and n.get('clickable') == 'true':
                    pill = n
                    break
            if pill:
                break
            time.sleep(2)
        log('团队胶囊 = %r' % (pill['box'] if pill else None,))
        if not pill:
            return
        pi.tap(pill['cx'], pill['cy'], wait=2.5)
        sheet = texts('v3_sheet')
        log('团队页文本 = %r' % ([t[:160] for t in sheet[:14]],))
        shot('51_team_sheet')

        # 点运行行看结果
        row = None
        x = pi.dump('v3_sheet2')
        for n in pi.nodes(x):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if 'scout' in d and '成功' in d:
                row = n
                break
        log('运行行 = %r' % (row['box'] if row else None,))
        if row:
            pi.tap(row['cx'], row['cy'], wait=2.0)
            dlg = texts('v3_dlg')
            log('结果弹窗 = %r' % ([t[:200] for t in dlg[:8]],))
            shot('52_run_result')
            # 关闭弹窗 + 关闭 sheet（不用 BACK）
            b = s0.find(pi.dump('v3_dlg2'), '关闭', clickable=True)
            if b:
                pi.tap(b[0]['cx'], b[0]['cy'], wait=1.5)
        # 关 sheet：点顶部拖拽区外的遮罩
        x = pi.dump('v3_close')
        pi.sh('input', 'keyevent', '111')      # ESC 关 Flutter sheet（此处无对话框）
        time.sleep(1.5)
        log('sheet 已关（ESC）')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm -rf "%s"' % FX],
                       capture_output=True, timeout=60)
        log('夹具清理后工作区 = ' + pi.sh('ls', '/storage/emulated/0/pi agent/default').strip().replace('\n', ', '))
    log('== 阶段3 验证结束 ==')


if __name__ == '__main__':
    main()
