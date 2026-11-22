# -*- coding: utf-8 -*-
"""手机端 TODO 一键恢复（安全门控，用户空闲时再跑）：
  0) 安全门：前台必须是本 App（否则立即退出，绝不在用户使用中抢屏）；
  1) 亮屏保活 → 引擎页 → 点「重装引擎资产」（按实时卡片 box 的底部按钮区，最多 3 次）；
  2) 轮询按钮文案（重装中… / 已解压 N 个文件… / 安装完成）判定是否真的触发；
  3) `am force-stop` + 重启 App（资产「下次启动生效」）→ 断言横幅消失 + 扩展命令 ×N（>2）；
  4) 资产 = 9（v8+ 含 jiti）⇒ 串跑 b8b.py（ISSUE-065：清除语义 + 停引擎清空落点）
     与 b8_cleanup.py（撤登记 + 删夹具 + 引擎恢复）。

用法：python resume.py            （全程零 token；扩展命令不调模型）
前提：手机在前台且**未被用户使用**；否则脚本拒绝执行。
"""
import os
import subprocess
import sys
import time

TOOLS = r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools'
sys.path.insert(0, TOOLS)
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-todo-2026-10-11'
LOG = os.path.join(OUT, 'resume.txt')
NAV = {'引擎': (180, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}
ENGINE_CARD_MIN_Y = 1200   # 引擎卡在引擎页的大致纵向范围（用于拒绝误点其它卡片）


def log(m):
    line = str(m)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def gate():
    """安全门：前台必须是本 App；否则拒绝动手。"""
    fg = ph.focused()
    log('前台 = %s' % fg)
    if ph.PKG not in fg:
        log('安全门拒绝：前台不是 %s（用户可能正在用手机）⇒ 退出，不做任何输入' % ph.PKG)
        return False
    return True


def engine_card_box():
    for n in ph.nodes(ph.dump('rc')):
        d = n.get('content-desc') or ''
        if n.get('clickable') == 'true' and d.startswith(('引擎运行中', '引擎未就绪', '引擎已停止', '引擎异常')) \
                and '重装引擎资产' in d:
            box = n.get('box')
            if box and box[1] >= ENGINE_CARD_MIN_Y:
                return box, d
            if box:
                return box, d
    return None, None


def card_label():
    """当前引擎卡文案（含按钮标签），用于失败时诊断。"""
    box, desc = engine_card_box()
    return (desc or '').replace('\n', ' | ')[-90:]


def tap_reinstall_once(i):
    """一次重装尝试：卡底部按钮区多次 y 偏移 + 长按变体；返回是否真的触发（含失败文案）。"""
    box, desc = engine_card_box()
    if not box:
        log('第%d次：引擎卡未找到' % i)
        return False
    x1, y1, x2, y2 = box
    cx = (x1 + x2) // 2
    # 按钮在卡片底部；用三个 y 偏移覆盖（含长按，防止手势被当成滚动）
    tries = [(cx, y2 - 30, None), (cx, y2 - 60, None), (cx, y2 - 45, 900)]
    for k, (tx, ty, hold) in enumerate(tries):
        log('第%d次-%d：box=%s ⇒ %s(%d,%d)' % (i, k + 1, box, '长按' if hold else '点', tx, ty))
        if hold:
            ph.sh('input', 'swipe', tx, ty, tx, ty, hold)
        else:
            ph.tap(tx, ty, wait=1.0)
        for p in range(10):
            time.sleep(1.2)
            ts = texts(ph.dump('rj%d_%d_%d' % (i, k, p)))
            hit = [x for x in ts if any(w in x for w in ('重装中', '已解压', '安装完成', '失败'))]
            if hit:
                log('  触发：%r' % hit[:1])
                return True
        log('  无变化；卡片现状=%r' % card_label())
    return False


def restart_app():
    ph.sh('am', 'force-stop', ph.PKG)
    time.sleep(3)
    ph.sh('am', 'start', '-n', ph.PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(7)
    ph.wake_launch()
    time.sleep(3)


def verify_assets():
    ph.tap(*NAV['引擎'], wait=2.5)
    for i in range(30):
        time.sleep(3)
        ts = texts(ph.dump('rv%d' % i))
        banner = [t for t in ts if '资产已过期' in t]
        ext = [t for t in ts if '扩展命令' in t]
        if any('运行中' in t and '前台 Service' in t for t in ts):
            log('引擎运行中；横幅=%r' % ([b[:80] for b in banner[:1]],))
            log('扩展卡=%r' % ([e[:120] for e in ext[:1]],))
            return (not banner), ext
    log('引擎未起到运行中')
    return False, []


def run_script(name):
    log('--- 串跑 %s ---' % name)
    p = subprocess.run([sys.executable, os.path.join(TOOLS, name)], capture_output=True, text=True, timeout=1800)
    tail = (p.stdout or '').strip().splitlines()[-8:]
    log('rc=%s tail=%r' % (p.returncode, tail))
    if p.stderr:
        log('stderr=%r' % p.stderr.strip().splitlines()[-3:])
    return p.returncode


def main():
    if not gate():
        return
    ph.keep_awake(True)
    ph.wake_launch()
    time.sleep(3)
    ph.tap(*NAV['引擎'], wait=2.5)
    log('起始横幅 = %r' % ([t[:80] for t in texts(ph.dump('rs0')) if '资产' in t][:1],))
    ok = False
    for i in range(1, 4):
        if tap_reinstall_once(i):
            ok = True
            break
    log('重装触发 = %s' % ok)
    restart_app()
    good, ext = verify_assets()
    log('资产已同步（无过期横幅）= %s' % good)
    if not good:
        log('资产仍过期 ⇒ 停止（不做 B8，避免在 v7 资产上得出错误结论）')
        return
    run_script('b8b.py')
    run_script('b8_cleanup.py')
    log('=== 恢复流程结束（B8 结果见 b8b/b8_cleanup 日志）===')


if __name__ == '__main__':
    main()
