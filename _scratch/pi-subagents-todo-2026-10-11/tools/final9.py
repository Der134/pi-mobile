# -*- coding: utf-8 -*-
"""⑤ 终验 v4（按 L67 重构判据）：
   等「工具调用已发出（步数≥2）+ 仍在流式」→ 点作曲区「停止生成」→ 等轮次结束（卡片此刻才进树）
   → 截图目视徽标应为灰「已中止」而不是红「执行失败 ✗」。"""
import io
import os
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-todo-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'final9.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
SRC = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/src'
PROMPT = ("Use the subagent tool with agent scout and async false to read 60 files under " + SRC +
          " in read only mode, one line per file. Wait for it to finish before replying.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_f9.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_f9.png', p)
    pi.sh('rm', '/sdcard/_f9.png')
    return p


def nodes(tag):
    for _ in range(3):
        try:
            return pi.nodes(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def find_node(ns, needle, clickable=False):
    for n in ns:
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if needle in d and (not clickable or n.get('clickable') == 'true'):
            return n
    return None


def streaming(ns):
    return find_node(ns, '停止生成', clickable=True) is not None


def steps(ts):
    for t in ts:
        m = re.search(r'(\d+) 轮 · (\d+) 步', t)
        if m:
            return int(m.group(1)), int(m.group(2))
    return None, None


def card_desc(ns):
    n = find_node(ns, '展开完整输出') or find_node(ns, '收起完整输出')
    return ((n.get('content-desc') or '') + (n.get('text') or ''))[:40] if n else None


def switch_model(want='deepseek/deepseek-flash'):
    s0.goto_rail('聊天')
    chip = find_node(nodes('m9chip'), ' · ', clickable=True)
    if not chip:
        return False
    cur = (chip.get('content-desc') or chip.get('text'))[:40]
    if want.split('/')[-1] in cur:
        log('模型 = %r' % cur)
        return True
    pi.tap(chip['cx'], chip['cy'], wait=2.0)
    for n in nodes('m9list'):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if d.startswith(want):
            pi.tap(n['cx'], n['cy'], wait=2.5)
            time.sleep(1.5)
            log('已切模型')
            return True
    return False


def type_send(text, tag):
    try:
        pi.sh('ime', 'disable', IME)
        time.sleep(1.2)
        s0.goto_rail('聊天')
        comp = [n for n in nodes(tag + '_c') if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 不可达'); return False
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
        pi.sh('input', 'keyevent', '123')
        for _ in range(90):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', text.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in nodes(tag + '_t')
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
        switch_model()
        if not type_send(PROMPT, 's9'):
            log('输入失败'); return
        stopped = False
        for i in range(30):
            time.sleep(3)
            ns = nodes('w9_%02d' % i)
            ts = [((n.get('content-desc') or '') + (n.get('text') or '')) for n in ns]
            r, s = steps(ts)
            stream = streaming(ns)
            if i % 2 == 0:
                log('轮询%02d 轮/步=%s/%s streaming=%s 卡片=%r' % (i, r, s, stream, card_desc(ns)))
            # 工具调用已发出（步数 ≥2）且仍在流式 ⇒ 现在停
            if stream and s is not None and s >= 2:
                log('★ 命中：步数=%s 且仍在流式 ⇒ 点「停止生成」' % s)
                btn = find_node(ns, '停止生成', clickable=True)
                if btn:
                    pi.tap(btn['cx'], btn['cy'], wait=2.0)
                    log('已点「停止生成」@%s' % time.strftime('%H:%M:%S'))
                    stopped = True
                    break
        if not stopped:
            log('未命中（步数未达 2 或未流式）'); shot('200_no_hit'); return
        # 等轮次结束（停止生成消失）⇒ 卡片此刻进树
        for k in range(12):
            time.sleep(3)
            ns = nodes('e9_%d' % k)
            ts = [((n.get('content-desc') or '') + (n.get('text') or '')) for n in ns]
            r, s = steps(ts)
            log('+%ds streaming=%s 卡片=%r 步=%s' % ((k + 1) * 3, streaming(ns), card_desc(ns), s))
            if card_desc(ns) and not streaming(ns):
                log('★ 轮次已结束且卡片可见 ⇒ 截图目视徽标')
                p = shot('201_card_after_abort')
                log('截图 = %s' % p)
                break
        else:
            shot('202_timeout')
            log('超时未等到卡片（截图 202）')
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== ⑤ 终验 v4 结束 ==')


if __name__ == '__main__':
    main()
