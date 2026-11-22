# -*- coding: utf-8 -*-
"""聚焦探针：① 引擎页可点节点清单（定位真按钮）② 清掉乱码扩展登记 ③ 点真按钮重装资产。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

LOG = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\probe_buttons.txt'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def dump_clickables(tag, region=None):
    xml = pi.dump(tag)
    out = []
    for n in pi.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        if region:
            x1, y1, x2, y2 = region
            if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                continue
        t = ((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
        out.append((n['box'], t[:70]))
    return xml, out


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    # 干净重拉：上一轮可能停在子页（无 rail）
    pi.sh('am', 'force-stop', pi.PKG)
    time.sleep(2)
    pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(6)
    pi.awake_foreground()

    # ① 引擎页可点节点（上部 1400px）
    s0.goto_rail('引擎')
    xml, cls = dump_clickables('pb_engine', region=(0, 0, 2136, 1400))
    log('引擎页可点节点（y<1400）：')
    for box, t in cls:
        log('   %s  %r' % (box, t))

    # ② 清掉乱码扩展登记
    s0.goto_rail('设置')
    s0.scroll_top('pb_set')
    row, _, _ = s0.scan_down('extensions（本地扩展路径）', 'pb_ext')
    log('extensions 行 = %r' % ((row.get('content-desc') or '').replace('\n', '/') if row else None))
    if row:
        pi.tap(row['cx'], row['cy'], wait=2.0)
        fields = [n for n in pi.nodes(pi.dump('pb_editor'))
                  if (n.get('class') or '').endswith('EditText')]
        if fields:
            pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
            for _ in range(200):
                pi.sh('input', 'keyevent', 'KEYCODE_DEL')
            pi.sh('input', 'keyevent', '111')
            time.sleep(1.0)
            s = s0.find(pi.dump('pb_save'), '保存', clickable=True)
            if s:
                pi.tap(s[0]['cx'], s[0]['cy'], wait=2.0)
            log('已清空并保存')
    s0.goto_rail('设置')
    s0.scroll_top('pb_chk')
    row2, _, _ = s0.scan_down('extensions（本地扩展路径）', 'pb_chk2')
    log('清空后行 = %r' % ((row2.get('content-desc') or '').replace('\n', '/') if row2 else None))

    # ③ 回引擎页，点真按钮（精确匹配 content-desc == '重装引擎资产' 的 clickable 节点）
    s0.goto_rail('引擎')
    xml = pi.dump('pb_engine2')
    exact = []
    for n in pi.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        d = (n.get('content-desc') or '').strip()
        if d in ('重装引擎资产', '安装引擎资产', '安装/重装资产'):
            exact.append(n)
    log('精确按钮命中 = %r' % [(n['box'], (n.get('content-desc') or '')[:20]) for n in exact])
    target = exact[0] if exact else None
    if target is None:
        # 退回：hero 卡右侧区域内的可点节点
        cand = [n for n in pi.nodes(xml) if n.get('clickable') == 'true'
                and 700 <= n['cy'] <= 900 and n['cx'] > 1200]
        log('退回候选 = %r' % [(n['box'], (n.get('content-desc') or '')[:30]) for n in cand])
        target = cand[0] if cand else None
    if target is None:
        log('未找到可点的资产按钮')
    else:
        pi.tap(target['cx'], target['cy'], wait=2.0)
        started = False
        for i in range(90):
            time.sleep(2)
            x = pi.dump('pb_asset_%02d' % i)
            ts = s0.texts(x)
            msg = [t for t in ts if ('重装中' in t or '解压中' in t or '已解压' in t or '安装完成' in t or '失败' in t)]
            banner = [t for t in ts if '引擎资产已过期' in t]
            if i % 5 == 0 or msg:
                log('轮询%02d msg=%r banner=%r' % (i, msg[:1], bool(banner)))
            if msg and ('安装完成' in msg[0] or '失败' in msg[0]):
                started = True
                break
            if not banner and i > 3:
                started = True
                break
        log('资产重装完成 = %s' % started)
        s0.shot('10_asset_after_retry')
    log('== probe_buttons 结束 ==')


if __name__ == '__main__':
    main()
