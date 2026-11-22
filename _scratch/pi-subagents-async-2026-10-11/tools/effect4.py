# -*- coding: utf-8 -*-
"""停止效果终验（v1.2.46）：用快照锁定**最新活 run 的 id** → 面板点停止 → 看是否提前结束（自然 2m5s）。"""
import io
import json
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-async-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'effect4.txt')
WS = '/storage/emulated/0/pi agent/default'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
PROMPT = ("Start a background scout run whose task is exactly this: run the bash command "
          "sleep 300 and then reply DONE. Do not do anything else. Do not wait for it yourself.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_e4.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_e4.png', p)
    pi.sh('rm', '/sdcard/_e4.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def live():
    raw = pi.sh('cat', '"%s/_asynclive.json"' % WS)
    try:
        return json.loads(raw)
    except Exception:
        return None


def run_line(r):
    import re
    st = re.search(r'"state":\s*"([^"]+)"', (r.get('terminal') or '').replace('\n', ' '))
    return 'run=%s state=%s events=%s log=%r stop=%r' % (
        (r.get('runId') or '')[:8], st.group(1) if st else 'missing', r.get('eventCount'),
        {k: v for k, v in (r.get('log') or {}).items() if k in ('Started', 'Ended', 'Duration')},
        r.get('stopRequests'))


def ids_now():
    snap = live() or {}
    return {r.get('runId') for r in (snap.get('runs') or [])}


def ensure_chat(tag):
    for attempt in range(3):
        try:
            s0.goto_rail('聊天')
            comp = [n for n in pi.nodes(pi.dump('%s_c%d' % (tag, attempt)))
                    if (n.get('class') or '').endswith('EditText')]
            if comp:
                return comp
        except BaseException:
            pass
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
    return []


def type_send(text, tag):
    try:
        pi.sh('ime', 'disable', IME)
        time.sleep(1.2)
        comp = ensure_chat(tag)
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


def top_row(xml):
    """面板里第一行后台运行（live-first 排序 ⇒ 顶部就是活 run）→ (短id, bounds)。"""
    import re
    for m in re.finditer(r'<node[^>]*?>', xml):
        t = m.group(0)
        mm = re.search(r'content-desc="([^"]*)"', t)
        d = (mm.group(1) if mm else '')
        if '后台运行' in d or '点一行' in d or '角色视图' in d:
            continue
        sid = re.match(r'^\s*([0-9a-f]{8})', d)
        if sid and ('运行中' in d or '启动中' in d or '已完成' in d or '异常' in d or '状态未知' in d or '已失效' in d):
            bb = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', t)
            return sid.group(1), (tuple(map(int, bb.groups())) if bb else None), d.replace('\n', ' | ')[:80]
    return None, None, ''


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        before = ids_now()
        log('发送前已知 run 数 = %d' % len(before))
        if not type_send(PROMPT, 'Z_send'):
            log('输入失败'); return
        # 等新 run 出现并锁定（sleep 300 ⇒ 窗口 5 分钟）
        target = None
        for i in range(20):
            time.sleep(4)
            snap = live() or {}
            new = [r for r in (snap.get('runs') or []) if r.get('runId') not in before]
            log('轮询%02d 新 run=%r' % (i, [(r.get('runId') or '')[:8] for r in new]))
            if new:
                target = new[0].get('runId')
                log('目标 = %s | %s' % (target[:8], run_line(new[0])))
                break
        if not target:
            log('未发现新 run'); return
        # 面板：顶部行应 = 该 run
        short, bounds, desc = None, None, ''
        for i in range(12):
            if not open_sheet('Z_%02d' % i):
                continue
            xml = pi.dump('Z_sheet_%02d' % i)
            short, bounds, desc = top_row(xml)
            log('面板尝试%02d 顶部行=%r desc=%r' % (i, short, desc))
            if short and target.startswith(short):
                break
            close = True
            pi.sh('input', 'keyevent', '111')
            time.sleep(1)
        if not (short and target.startswith(short)):
            log('顶部行与目标不一致（short=%r target=%s）—— 停止结果不可归因，放弃本轮' % (short, target[:8]))
            return
        st_btn = [n for n in s0.find(pi.dump('Z_stop_sheet'), '停止', clickable=True)
                  if '运行中的行右侧' not in (n.get('content-desc') or '')]
        log('停止按钮=%s' % bool(st_btn))
        if not st_btn:
            return
        shot('101_before_stop')
        t0 = time.time()
        pi.tap(st_btn[0]['cx'], st_btn[0]['cy'], wait=2.5)
        log('已点停止 @%s（目标 %s）' % (time.strftime('%H:%M:%S'), target[:8]))
        for k in range(6):
            time.sleep(10)
            snap = live() or {}
            hit = [r for r in (snap.get('runs') or []) if r.get('runId') == target]
            log('+%ds %s' % ((k + 1) * 10, run_line(hit[0]) if hit else '目标已不在前 3'))
            if hit and (hit[0].get('log') or {}).get('Ended'):
                log('★ 提前结束：点击后约 %ds 出现 Ended=%s（自然时长应为 5m5s）' % (
                    int(time.time() - t0), (hit[0]['log'] or {}).get('Ended')))
                break
        shot('102_after_stop')
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 停止效果终验结束 ==')


if __name__ == '__main__':
    main()
