"""把引擎页滚到顶并启动引擎；失败时导出诊断。"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[se2] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def to_engine():
    nav = ph.dump('se2_nav')
    hits = [n for n in ph.nodes(nav) if (n.get('content-desc') or '').strip() == '引擎']
    if hits:
        ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)


def engine_top():
    for i in range(10):
        xml = ph.dump(f'se2_top_{i:02d}')
        ts = texts(xml)
        if any(('启动引擎' in t) or ('停止引擎' in t) or ('强制重启' in t) for t in ts):
            return xml, i
        ph.swipe(30, 700, 30, 2600, ms=350, wait=0.5)   # 左边缘，避开卡内滚动区
    return xml, -1


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('se2-start')
    to_engine()
    xml, idx = engine_top()
    log(f'找到按钮行（第 {idx} 次回顶）；hero={[t for t in texts(xml) if "前台 Service" in t][:1]}')
    btn = [n for n in ph.nodes(xml) if '启动引擎' in (n.get('content-desc') or '')]
    if not btn:
        log('启动引擎按钮不存在；当前按钮=' + repr([t for t in texts(xml) if '引擎' in t][:6]))
    else:
        ph.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
        for i in range(50):
            time.sleep(2)
            xml = ph.dump('se2_wait')
            ts = texts(xml)
            hero = [t for t in ts if '前台 Service' in t]
            if hero and '运行中' in hero[0]:
                log('引擎已启动：' + repr(hero[0][:120]))
                break
            if hero and ('异常' in hero[0] or '错误' in hero[0]):
                log('引擎异常：' + repr(hero[0][:200]))
                break
        else:
            log('90s 超时未运行')
    ph.shot('se2_final', tag='se2')

    # 若仍不运行：导出诊断取最新 stderr
    ts = texts(ph.dump('se2_final_dump'))
    if not any('运行中' in t and '前台 Service' in t for t in ts):
        exp = [n for n in ph.nodes(ph._read_text(os.path.join(ph.SHOTS, 'se2_final_dump.xml')))
               if '导出诊断包' in (n.get('content-desc') or '')]
        if not exp:
            ph.swipe(30, 700, 30, 2600, ms=350, wait=0.5)
            x2 = ph.dump('se2_exp')
            exp = [n for n in ph.nodes(x2) if '导出诊断包' in (n.get('content-desc') or '')]
        if exp:
            ph.tap(exp[0]['cx'], exp[0]['cy'], wait=5.0)
            out = ph.sh('ls', '-t', '/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/')
            names = [x for x in out.split() if x.startswith('diagnostics-')]
            if names:
                dst = os.path.join(ph.OUT, 'diag', names[0])
                subprocess.run([ph.ADB, '-s', ph.SERIAL, 'pull',
                                '/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/' + names[0], dst],
                               capture_output=True, timeout=120)
                log('最新诊断=' + dst)

    with open(os.path.join(ph.OUT, 'start_engine2.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
