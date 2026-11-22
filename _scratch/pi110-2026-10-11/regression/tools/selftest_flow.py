# -*- coding: utf-8 -*-
"""自测③（**不碰设备**）：把 run.py 只读阶段的 IO 出口直接绑到**夹具副本**，
验证控制流/解析/判据/报告生成 —— 不模拟 adb，不走 `dump()`，只替 `rh.gate/dump/shot`。

夹具 = `_scratch/pi110-2026-10-11/shots/` 与 tablet-closeout 的真实 dump **副本**
（副本落在 dryrun/fixtures/，绝不对原证据做任何写操作）。
"""
import io
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh      # noqa: E402
import run     # noqa: E402

HIST = r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11\shots'
CO = r'F:\workspace\pi-mobile\_scratch\tablet-closeout-2026-10-10\shots'
DRY = os.path.join(rh.REG, 'dryrun')
FIX = os.path.join(DRY, 'fixtures')
LINES = []
CALLS = []
OUTF = os.path.join(rh.REG, 'tools', 'selftest3_flow.txt')
FROM_PIL = None


def w(m):
    LINES.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def make_fixtures():
    os.makedirs(FIX, exist_ok=True)
    out = {}
    for src, n in [(HIST, 'es_nav.xml'), (HIST, 'tc_chat.xml'), (HIST, 'tc_tools.xml'),
                   (HIST, 'es_engine.xml'), (HIST, 'tc_set.xml'),
                   (CO, 'r1_sheet.xml'), (CO, 'r1_appearance.xml'),
                   (CO, 'r1_sheet.png'), (HIST, 'engine_state.png')]:
        p = os.path.join(src, n)
        if os.path.exists(p):
            dst = os.path.join(FIX, n)
            shutil.copyfile(p, dst)
            out[n] = dst
    return out


F = {}


def portrait():
    """合成竖屏 2136x3200 占位图（干跑用；真实运行是真机截图）。
    注意：卡片采样只验证「代码路径 + 判据口径」，颜色数值必须由真机跑出来才算证据。"""
    p = os.path.join(DRY, '_portrait_stub.png')
    if not os.path.exists(p):
        from PIL import Image
        src = Image.open(F['r1_sheet.png']).convert('RGB')
        src = src.resize((2136, int(src.size[1] * 2136 / src.size[0])))
        canvas = Image.new('RGB', (2136, 3200), (250, 249, 245))
        canvas.paste(src.crop((0, 0, 2136, min(3200, src.size[1]))), (0, 0))
        canvas.save(p)
    return p


def serve_map():
    """每个 dump tag → 用哪个夹具（真实阶段的命名）。"""
    M = {
        'gate_home': 'es_nav.xml',
        'rail_聊天': 'es_nav.xml', 'rail_会话': 'es_nav.xml',
        'rail_引擎': 'es_nav.xml', 'rail_设置': 'es_nav.xml',
        'chat_page': 'tc_chat.xml',
        'sessions_page': 'tc_tools.xml',
        'engine_page': 'es_engine.xml',
        'set_top': 'tc_set.xml',
        'set_chat_formodel': 'r1_sheet.xml',
        'picker_open': 'r1_sheet.xml',
        'picker_after': 'es_nav.xml',
        'picker_after_state': 'es_nav.xml',
        'set_scroll0': 'tc_set.xml',
        'tools_page': 'tc_tools.xml',
        'th_set0': 'r1_appearance.xml',
        'th_sheet': 'r1_sheet.xml',
        'th_close': 'r1_sheet.xml',
        'th_close2': 'es_nav.xml',
        'th_verify': 'r1_appearance.xml',
        'th_verify1': 'r1_appearance.xml',
        'wrap_final': 'tc_chat.xml',
        'wrap_theme': 'r1_appearance.xml',
    }
    return M


def install_flow_stub():
    M = serve_map()

    def fake_dump(tag):
        CALLS.append(('dump', tag))
        if tag in M:
            return io.open(F[M[tag]], encoding='utf-8', errors='ignore').read()
        for pref in ('engine_scroll', 'set_scroll', 'th_verify', 'th_set', 'tsw_', 'aa_', 'dbg', 'rail_'):
            if tag.startswith(pref):
                fb = 'es_engine.xml' if tag.startswith('engine_scroll') else (
                    'tc_set.xml' if tag.startswith('set_scroll') else (
                        'r1_appearance.xml' if tag.startswith('th_set') or tag.startswith('th_verify')
                        else 'es_nav.xml'))
                return io.open(F[fb], encoding='utf-8', errors='ignore').read()
        CALLS.append(('dump-MISS', tag))
        return '<hierarchy rotation="0"></hierarchy>'

    def fake_shot(name):
        CALLS.append(('shot', name))
        from PIL import Image
        return Image.open(portrait()).convert('RGB')

    def fake_gate(tag):
        CALLS.append(('gate', tag))
        return ('Window{c9999fa u0 com.pipocket.pipoc/com.pipocket.pipocket.MainActivity}',
                rh.WANT_SIZE)

    run.gate = fake_gate
    run.dump = fake_dump
    run.shot = fake_shot
    rh.SHOTS = os.path.join(DRY, 'shots')
    rh.LOGS = os.path.join(DRY, 'logs')
    for d in (rh.SHOTS, rh.LOGS):
        os.makedirs(d, exist_ok=True)


def main():
    global F
    w('=== 自测③ 只读阶段流程干跑（夹具副本，不接设备）===')
    F = make_fixtures()
    w('夹具 = %d → %s' % (len(F), FIX))
    install_flow_stub()
    args = type('A', (), {'stages': 'gate,chat,sessions,engine,settings,themes,wrap',
                          'theme_switch': False, 'out': os.path.join(DRY, 'DRYRUN-REPORT.md')})()
    err = None
    t0 = time.strftime('%Y-%m-%d %H:%M:%S')
    try:
        for name in args.stages.split(','):
            w('--- 阶段 %s ---' % name)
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
    run.write_report(args, args.stages.split(','), t0, t1, err)
    w('结论：%s' % ('PASS（控制流贯通、无异常）' if err is None else 'FAIL（见上）'))
    w('verdict 条数 = %d' % len(rh.VERDICTS))
    for v in rh.VERDICTS:
        w('   [%s] %-46s %s | %s' % (v[0], v[1][:46], v[2], v[3][:64]))
    miss = [c for c in CALLS if c[0] == 'dump-MISS']
    w('未映射 dump tag = %d %s' % (len(miss), [c[1] for c in miss][:8]))
    rep = os.path.join(DRY, 'DRYRUN-REPORT.md')
    w('干跑报告 = %s（%d 字节）' % (rep, os.path.getsize(rep) if os.path.exists(rep) else -1))
    with io.open(OUTF, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(LINES) + '\n')
    w('输出 = %s' % OUTF)
    return 0 if err is None else 1


if __name__ == '__main__':
    sys.exit(main())
