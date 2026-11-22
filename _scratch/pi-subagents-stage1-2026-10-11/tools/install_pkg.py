# -*- coding: utf-8 -*-
"""阶段 1-a：App 内安装 npm:pi-subagents（禁 IME 保证字面输入；含目标回显校验）。零 token。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage1-2026-10-11'
os.makedirs(os.path.join(OUT, 'shots'), exist_ok=True)
LOG = os.path.join(OUT, 'install.txt')
SHOTS = os.path.join(OUT, 'shots')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
TARGET = 'npm:pi-subagents'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s1.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s1.png', p)
    pi.sh('rm', '/sdcard/_s1.png')
    return p


def texts(tag):
    return s0.texts(pi.dump(tag))


def find_exact(xml, label, clickable=True):
    out = []
    for n in pi.nodes(xml):
        if clickable and n.get('clickable') != 'true':
            continue
        if ((n.get('text') or '').strip() == label) or ((n.get('content-desc') or '').strip() == label):
            out.append(n)
    return out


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
        pi.sh('ime', 'disable', IME)
        ok_ime = True
        time.sleep(1)

        # 设置页 → CLI 面板
        s0.goto_rail('设置')
        s0.scroll_top('s1_set_top')
        listbtn = None
        xml = None
        for i in range(14):
            xml = pi.dump('s1_scan_%02d' % i)
            hits = find_exact(xml, '列出已安装')
            if hits:
                listbtn = hits[0]
                break
            pi.swipe(1068, 2600, 1068, 900, ms=420, wait=0.8)
        if not listbtn:
            log('未找到「列出已安装」⇒ CLI 面板定位失败')
            return
        log('CLI 面板定位：列出已安装 box=%r' % (listbtn['box'],))
        insts = find_exact(xml, '安装')
        panel = min(insts, key=lambda n: abs(n['cy'] - listbtn['cy'])) if insts else None
        log('面板「安装」按钮 = %r' % (panel['box'] if panel else None,))
        if not panel:
            return
        pi.tap(panel['cx'], panel['cy'], wait=2.0)

        # 对话框 1
        x1 = pi.dump('s1_dlg1')
        t1 = [t for t in s0.texts(x1) if '安装扩展' in t]
        log('对话框1 标题命中 = %r' % (t1[:1],))
        fields = [n for n in pi.nodes(x1) if (n.get('class') or '').endswith('EditText')]
        if not fields:
            log('对话框1 无输入框'); return
        pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
        pi.sh('input', 'text', TARGET)
        time.sleep(0.8)
        val = [n.get('text') for n in pi.nodes(pi.dump('s1_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('对话框1 输入值 = %r' % (val,))
        if not any((v or '').strip() == TARGET for v in val):
            log('输入非字面，终止'); return
        # 对话框1 的「安装」按钮：标题下方的可点节点
        title = [n for n in pi.nodes(pi.dump('s1_dlg1b')) if '安装扩展' in (n.get('content-desc') or '') + (n.get('text') or '')]
        y0 = title[0]['cy'] if title else 0
        btns = [n for n in find_exact(pi.dump('s1_dlg1c'), '安装') if n['cy'] > y0]
        if not btns:
            log('对话框1 安装按钮未找到'); return
        pi.tap(btns[0]['cx'], btns[0]['cy'], wait=2.0)

        # 对话框 2（回显 install 目标）
        x2 = pi.dump('s1_dlg2')
        ts2 = s0.texts(x2)
        echo = [t for t in ts2 if 'install ' in t]
        log('对话框2 回显 = %r' % (echo[:1],))
        safe = [t for t in ts2 if '安全提示' in t]
        log('对话框2 安全提示在场 = %s' % bool(safe))
        shot('01_confirm_dialog')
        go = find_exact(x2, '我已了解，安装')
        if not go:
            log('确认按钮未找到'); return
        pi.tap(go[0]['cx'], go[0]['cy'], wait=2.0)

        # 轮询安装完成（按钮重新可点 = cliRunning 结束）
        done = False
        last = ''
        for i in range(150):
            time.sleep(4)
            ts = texts('s1_run_%03d' % i)
            joined = '\n'.join(ts)
            key = [t for t in ts if ('pi-subagents' in t or 'npm' in t.lower()
                                     or 'error' in t.lower() or 'Installed' in t or '安装' in t)]
            if i % 5 == 0:
                log('轮询%03d：%r' % (i, [k[:100] for k in key[-4:]]))
            last = joined
            if find_exact(pi.dump('s1_btn_%03d' % i), '列出已安装'):
                done = True
                break
        log('安装流程结束 = %s' % done)
        shot('02_after_install')
        hits = [t for t in texts('s1_out') if 'pi-subagents' in t or 'Installed' in t or 'added' in t or 'error' in t.lower()]
        log('输出面板命中 = %r' % ([h[:200] for h in hits[-6:]],))

        # 列出已安装
        lb = find_exact(pi.dump('s1_list'), '列出已安装')
        if lb:
            pi.tap(lb[0]['cx'], lb[0]['cy'], wait=2.0)
            time.sleep(6)
            hits2 = [t for t in texts('s1_list_out') if 'pi-subagents' in t or 'npm:' in t or 'Installed' in t]
            log('列出已安装输出 = %r' % ([h[:220] for h in hits2[-5:]],))
            shot('03_list_installed')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME)
            time.sleep(1)
            pi.sh('ime', 'set', IME)
            log('IME 恢复 = %s' % (IME in pi.sh('ime', 'list', '-s')))
    log('== stage1-a 结束 ==')


if __name__ == '__main__':
    main()
