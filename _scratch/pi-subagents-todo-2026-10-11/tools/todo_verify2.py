# -*- coding: utf-8 -*-
"""v1.2.47 TODO 收尾验证 v2：模型先切 flash → 面板内滚动取全部新分区 → 清理 → 后台运行+停止（通知/已中止）。"""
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
LOG = os.path.join(OUT, 'verify2.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
PROMPT = ("Start a background scout run whose task is exactly this: run the bash command "
          "sleep 90 and then reply DONE. Do not do anything else. Do not wait for it yourself.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_t2.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_t2.png', p)
    pi.sh('rm', '/sdcard/_t2.png')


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


def switch_model():
    """把模型切到 opencode-go / deepseek-v4-flash（装 APK 后会回到默认模型）。"""
    s0.goto_rail('聊天')
    x = pi.dump('m_chip')
    chip = None
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if n.get('clickable') == 'true' and ' · ' in d and any(k in d for k in ('deepseek', 'opencode', 'minimax')):
            chip = n
            break
    if not chip:
        log('模型 chip 未找到'); return False
    cur = (chip.get('content-desc') or chip.get('text'))[:40]
    log('当前模型 = %r' % cur)
    if 'deepseek-v4-flash' in cur and 'opencode' in cur:
        return True
    pi.tap(chip['cx'], chip['cy'], wait=2.0)
    x2 = pi.dump('m_list')
    tgt = None
    for n in pi.nodes(x2):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if d.startswith('opencode-go/deepseek-v4-flash'):
            tgt = n
            break
    if not tgt:
        log('模型列表无 opencode-go/deepseek-v4-flash')
        close_sheet()
        return False
    pi.tap(tgt['cx'], tgt['cy'], wait=2.5)
    time.sleep(1.5)
    ts = texts('m_after')
    log('切换后 = %r' % ([t for t in ts if ' · ' in t and any(k in t for k in ('deepseek', 'opencode'))][:2],))
    return True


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
        ok_model = switch_model()
        log('flash 模型就绪 = %s' % ok_model)

        # ① 面板：滚动取全部分区
        if not open_sheet('v2'):
            log('面板未打开'); return
        seen = []
        for k in range(6):
            ts = texts('v2_scroll_%d' % k)
            titles = [t[:60] for t in ts if t.startswith(('委派运行', '后台运行', '历史委派', '子代理设置', '角色视图'))]
            seen.extend(titles)
            rows = [t[:110] for t in ts if t.startswith(('scout', 'worker', 'oracle', 'run ')) or ('已完成' in t and ' · ' in t)]
            log('滚动%d 标题=%r' % (k, titles))
            if k == 0:
                shot('120_sheet_top')
            if any('子代理设置' in x for x in titles):
                shot('121_sheet_settings')
                log('设置区文本 = %r' % ([t[:110] for t in ts if 'toolActivation' in t or 'maxActiveAsyncRuns' in t or '常驻' in t or '上限' in t][:4],))
                break
            pi.sh('input', 'swipe', '1068', '2500', '1068', '900', '420')
            time.sleep(1.2)
        log('出现过的分区 = %r' % (sorted(set(seen)),))

        # ② 工具常驻开关（若可见）
        x = pi.dump('v2_sw')
        sw = None
        for n in pi.nodes(x):
            if (n.get('class') or '').endswith('Switch'):
                sw = n
                break
        if sw:
            before = sw.get('checked')
            log('Switch checked(before) = %s' % before)
            pi.tap(sw['cx'], sw['cy'], wait=2.5)
            time.sleep(2)
            log('开关提示 = %r' % ([t for t in texts('v2_sw_msg') if '配置' in t or '写入' in t][:2],))
            # 重开 + 滚到底核对
            close_sheet()
            if open_sheet('v2b'):
                for _ in range(6):
                    ts = texts('v2b_s')
                    if any('子代理设置' in t for t in ts):
                        break
                    pi.sh('input', 'swipe', '1068', '2500', '1068', '900', '420')
                    time.sleep(1.0)
                xb = pi.dump('v2b_sw')
                swb = None
                for n in pi.nodes(xb):
                    if (n.get('class') or '').endswith('Switch'):
                        swb = n
                        break
                log('Switch checked(after) = %s' % (swb.get('checked') if swb else None,))

                # ③ 清理僵尸 run（清理按钮）
                clean = s0.find(xb, '清理', clickable=True)
                log('清理按钮 = %d' % len(clean))
                if clean:
                    pi.tap(clean[0]['cx'], clean[0]['cy'], wait=1.8)
                    dlg = pi.dump('v2_dlg')
                    log('确认弹层 = %r' % ([t[:50] for t in s0.texts(dlg) if '清理' in t or '取消' in t][:3],))
                    confirm = s0.find(dlg, '清理', clickable=True)
                    if confirm:
                        pi.tap(confirm[-1]['cx'], confirm[-1]['cy'], wait=2.5)
                        time.sleep(2)
                        log('清理提示 = %r' % ([t for t in texts('v2_cl_msg') if '已清理' in t or '失败' in t][:2],))
                else:
                    log('（当前没有可清理的行：僵尸已清）')
                close_sheet()
        else:
            close_sheet()
            log('设置区 Switch 不可见（滚动未到）')

        # ④ 后台运行 → 停止 → 完成通知 + 已中止
        if not ok_model:
            log('模型未切到 flash，仍继续（成本按当前模型计）')
        if not type_send(PROMPT, 'v2_send'):
            log('输入失败'); return
        short = None
        for i in range(15):
            time.sleep(3)
            if not open_sheet('v2r_%02d' % i):
                continue
            x = pi.dump('v2r_sheet_%02d' % i)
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
        if short:
            st_btn = [n for n in s0.find(pi.dump('v2r_stop'), '停止', clickable=True)
                      if '运行中的行右侧' not in (n.get('content-desc') or '')]
            log('停止按钮 = %s（目标 %s）' % (bool(st_btn), short))
            if st_btn:
                pi.tap(st_btn[0]['cx'], st_btn[0]['cy'], wait=2.5)
                log('已点停止')
                for k in range(8):
                    time.sleep(3)
                    ts = texts('v2n_%d' % k)
                    notif = [t for t in ts if '后台运行' in t and any(x in t for x in ('已完成', '异常', '已失效'))]
                    cards = [t for t in ts if t.startswith('subagent')]
                    abort = [t for t in cards if '已中止' in t]
                    log('+%ds 通知=%r 工具卡=%r 已中止=%s' % ((k + 1) * 3, [n[:80] for n in notif[:1]], [c[:60] for c in cards[:1]], bool(abort)))
                    if notif and cards:
                        shot('122_after_stop')
                        break
        else:
            log('未捕捉到运行中行')
            close_sheet()
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== v2 结束 ==')


if __name__ == '__main__':
    main()
