# -*- coding: utf-8 -*-
"""自测③ —— **端到端干跑（零设备接触）**：把 pi 模块的 adb 出口换成脚本化桩，
用真实历史 dump 走完 run.py 的全部只读阶段，验证控制流/解析/报告生成。

原理：rh 只用 pi.sh/pi.pull 两个出口触及设备。桩：
  * pi.sh('uiautomator','dump',...)      → 依次吐出**夹具副本**里的真实 dump 文本；
  * pi.sh('dumpsys','window','displays') → 固定返回含 com.pipocket.pipoc 的 mCurrentFocus；
  * pi.sh('screencap','-p',remote)       → 记录一次待拉取；
  * pi.pull(remote, local)               → 把夹具 PNG 拷到 local（保证 PIL 采样路径真实）；
  * 其余 pi.sh（input/rm/settings…）      → 只记日志，不发命令。
**所有桩输出一律落在 dryrun/shots/，绝不写回真实证据目录**（20:4x 曾因桩把 PNG 写回
`_scratch/pi110-2026-10-11/shots/*.xml` 造成证据文件被覆盖；夹具副本与只写 dryrun 是修复）。
"""
import io
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh      # noqa: E402
import pi as pimod  # noqa: E402
import run     # noqa: E402

HIST = r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11\shots'
CO = r'F:\workspace\pi-mobile\_scratch\tablet-closeout-2026-10-10\shots'
DRY = os.path.join(rh.REG, 'dryrun')
FIX = os.path.join(DRY, 'fixtures')
OUTF = os.path.join(rh.REG, 'tools', 'selftest3_dryrun.txt')
LINES = []
CALLS = []
PULLS = [0]
IDX = [0]


def w(m):
    LINES.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


# ---------------------------------------------------------------- 夹具副本
FIX_FILES = [
    (HIST, 'es_nav.xml'), (HIST, 'tc_chat.xml'), (HIST, 'tc_tools.xml'),
    (HIST, 'es_engine.xml'), (HIST, 'tc_set.xml'),
    (CO, 'r1_sheet.xml'), (CO, 'r1_appearance.xml'),
]
FIX_PNGS = [(HIST, 'engine_state.png'), (CO, 'r1_sheet.png')]


def make_fixtures():
    os.makedirs(FIX, exist_ok=True)
    tgt = {}
    for src, n in FIX_FILES + FIX_PNGS:
        p = os.path.join(src, n)
        if not os.path.exists(p):
            w('[fix] 缺夹具 %s' % p)
            continue
        dst = os.path.join(FIX, n)
        shutil.copyfile(p, dst)
        tgt[n] = dst
    return tgt


FIXT = {}


def portrait_png():
    """合成一张 2136x3200 的竖屏占位图（干跑用；真实运行用的是真机截图）。"""
    p = os.path.join(DRY, '_portrait_stub.png')
    if not os.path.exists(p):
        from PIL import Image
        src = Image.open(FIXT['r1_sheet.png']).convert('RGB')
        src = src.resize((2136, int(src.size[1] * 2136 / src.size[0])))
        canvas = Image.new('RGB', (2136, 3200), (250, 249, 245))
        canvas.paste(src.crop((0, 0, 2136, min(3200, src.size[1]))), (0, 0))
        canvas.save(p)
    return p


def seq():
    """按 run.py 阶段顺序给出的 dump 夹具（全部来自副本，只读）。"""
    P = []
    P.append(FIXT['es_nav.xml'])          # gate_home
    P.append(FIXT['es_nav.xml'])          # rail_聊天
    P.append(FIXT['tc_chat.xml'])         # chat_page
    P.append(FIXT['es_nav.xml'])          # rail_会话
    P.append(FIXT['tc_tools.xml'])        # sessions_page（借用：只要有行即可）
    P.append(FIXT['es_nav.xml'])          # rail_引擎
    P.append(FIXT['es_engine.xml'])       # engine_page
    P += [FIXT['es_engine.xml']] * 6      # engine_scroll0..5
    P.append(FIXT['es_nav.xml'])          # rail_设置
    P.append(FIXT['tc_set.xml'])          # set_top
    P.append(FIXT['es_nav.xml'])          # rail_聊天（模型选择器前置）
    P.append(FIXT['r1_sheet.xml'])        # set_chat_formodel（借真实 sheet：含模型键 + Scrim）
    P.append(FIXT['r1_sheet.xml'])        # picker_open
    P.append(FIXT['r1_sheet.xml'])        # picker_after
    P.append(FIXT['es_nav.xml'])          # picker_after_state / rail_设置
    P.append(FIXT['tc_set.xml'])          # set_scroll0（含内置工具卡）
    P.append(FIXT['tc_tools.xml'])        # tools_page
    P.append(FIXT['es_nav.xml'])          # rail_设置（主题）
    P.append(FIXT['r1_appearance.xml'])   # th_set0（外观行）
    P.append(FIXT['r1_sheet.xml'])        # th_sheet
    P.append(FIXT['r1_sheet.xml'])        # th_close
    P.append(FIXT['es_nav.xml'])          # th_close2 / rail_设置
    P.append(FIXT['r1_appearance.xml'])   # th_verify
    P.append(FIXT['es_nav.xml'])          # wrap: rail_聊天
    P.append(FIXT['tc_chat.xml'])         # wrap_final
    P.append(FIXT['es_nav.xml'])          # wrap: rail_设置
    P.append(FIXT['r1_appearance.xml'])   # wrap_theme
    P.append(FIXT['es_nav.xml'])          # wrap: rail_聊天
    return P


SEQ = []


def fake_sh(*args, timeout=120):
    a = [str(x) for x in args]
    CALLS.append(a)
    if a[:2] == ['uiautomator', 'dump']:
        s = io.open(SEQ[IDX[0] % len(SEQ)], encoding='utf-8', errors='ignore').read()
        IDX[0] += 1
        return s
    if a[:1] == ['dumpsys']:
        return 'Display: mCurrentFocus=Window{c9999fa u0 com.pipocket.pipoc/com.pipocket.pipocket.MainActivity}'
    if a[:1] == ['screencap']:
        return ''
    if a[:2] == ['settings', 'get']:
        return 'com.iflytek.inputmethod.miui/.FlyIME'
    return ''


def fake_pull(remote, local):
    PULLS[0] += 1
    # 一律写到 dryrun 内（自检：桩输出绝不出 dryrun）
    assert os.path.abspath(local).lower().startswith(os.path.abspath(DRY).lower()), \
        '桩输出越界：%s' % local
    src = FIXT['engine_state.png'] if 'probe' in local else portrait_png()
    shutil.copyfile(src, local)
    return local


def install_stub():
    global SEQ
    SEQ = seq()
    pimod.sh = fake_sh
    pimod.pull = fake_pull
    rh.pi.sh = fake_sh
    rh.pi.pull = fake_pull
    rh.SHOTS = os.path.join(DRY, 'shots')
    rh.OUT = DRY
    pimod.SHOTS = rh.SHOTS
    pimod.OUT = DRY
    th = sys.modules.get('th')
    if th is not None:
        th.OUT = DRY
    os.makedirs(rh.SHOTS, exist_ok=True)


def main():
    w('=== 自测③ 端到端干跑（桩替 adb；不接设备）===')
    FIXT.update(make_fixtures())
    for d in (os.path.join(DRY, 'shots'), os.path.join(DRY, 'logs')):
        os.makedirs(d, exist_ok=True)
    rh.SHOTS = os.path.join(DRY, 'shots')
    rh.LOGS = os.path.join(DRY, 'logs')
    install_stub()
    w('夹具副本 = %d 个 → %s' % (len(FIXT), FIX))
    w('dump 序列长度 = %d' % len(SEQ))
    args = type('A', (), {'stages': 'gate,chat,sessions,engine,settings,themes,wrap',
                          'theme_switch': False, 'out': os.path.join(DRY, 'DRYRUN-REPORT.md')})()
    ran = args.stages.split(',')
    err = None
    import time
    t0 = time.strftime('%Y-%m-%d %H:%M:%S')
    try:
        for name in ran:
            w('--- 干跑阶段 %s ---' % name)
            run.STAGES[name]()
    except SystemExit as e:
        err = e
        w('!! SystemExit: %s' % e)
    except Exception as e:                                   # noqa: BLE001
        import traceback
        err = e
        w('!! 异常: %s' % e)
        w(traceback.format_exc())
    t1 = time.strftime('%Y-%m-%d %H:%M:%S')
    run.write_report(args, ran, t0, t1, err)
    kinds = {}
    for c in CALLS:
        k = ' '.join(c[:2]) if c else ''
        kinds[k] = kinds.get(k, 0) + 1
    w('被调用的 adb 出口统计（全部为桩，未触真机）：')
    for k in sorted(kinds):
        w('   %-22s x%d' % (k, kinds[k]))
    w('pull 次数 = %d（截图/探针，均为本地拷贝）' % PULLS[0])
    w('结论：%s' % ('PASS（无异常，控制流贯通）' if err is None else '见上方异常'))
    rep = os.path.join(DRY, 'DRYRUN-REPORT.md')
    w('干跑报告 = %s（存在=%s，%d 字节）' % (rep, os.path.exists(rep),
                                        os.path.getsize(rep) if os.path.exists(rep) else -1))
    w('verdict 条数 = %d' % len(rh.VERDICTS))
    for v in rh.VERDICTS:
        w('   [%s] %s = %s | %s' % (v[0], v[1], v[2], v[3][:70]))
    with io.open(OUTF, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(LINES) + '\n')
    w('输出 = %s' % OUTF)
    return 0 if err is None else 1


if __name__ == '__main__':
    sys.exit(main())
