# -*- coding: utf-8 -*-
"""阶段 0 验证（平板）：v1.2.37 资产更新 → 扩展可加载（ISSUE-098 修）→ /uidemo2 转发 → 清理。

零 token（/uidemo2 是扩展命令）。坐标一律 dump 现算；每步截图。
"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)
LOG = os.path.join(OUT, 'stage0.txt')
FIXTURE = r'F:\workspace\pi-mobile\pipocket\fixtures\uidemo2.ts'
REMOTE_DIR = '/sdcard/Download/pipocket-ext'
REMOTE = REMOTE_DIR + '/uidemo2.ts'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def texts(xml):
    out = []
    for n in pi.nodes(xml):
        t = ((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
        if t:
            out.append(t)
    return out


def has(xml, key):
    return any(key in t for t in texts(xml))


def find(xml, key, clickable=None, region=None):
    out = []
    for n in pi.nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if key in blob:
            if region:
                x1, y1, x2, y2 = region
                if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                    continue
            out.append(n)
    return out


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s0.png')
    p = os.path.join(SHOTS, name if name.lower().endswith('.png') else name + '.png')
    pi.pull('/sdcard/_s0.png', p)
    pi.sh('rm', '/sdcard/_s0.png')
    return p


def goto_rail(label):
    xml = pi.dump('rail')
    hits = find(xml, label, clickable=True, region=(0, 0, 400, 3200))
    if not hits:
        raise SystemExit('RAIL-FAIL: ' + label)
    pi.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    return pi.dump('after_' + label)


def scroll_top(tag):
    for _ in range(8):
        pi.swipe(1068, 900, 1068, 2600, ms=350, wait=0.4)
    return pi.dump(tag)


def scan_down(key, tag, tries=16):
    for i in range(tries):
        xml = pi.dump('%s_%02d' % (tag, i))
        hits = find(xml, key)
        if hits:
            return hits[0], xml, i
        pi.swipe(1068, 2600, 1068, 900, ms=420, wait=0.8)
    return None, xml, tries


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    pi.awake_foreground()
    log('== 阶段0 开始（平板 %s）==' % pi.SERIAL)

    # 1) 引擎页：更新资产
    xml = goto_rail('引擎')
    hero = [t for t in texts(xml) if '前台 Service' in t]
    log('引擎 hero = ' + repr(hero[:1]))
    btn = None
    for key in ('重装引擎资产', '安装引擎资产', '安装/重装资产'):
        hits = find(xml, key, clickable=True)
        if hits:
            btn = (key, hits[0])
            break
    log('资产按钮 = ' + repr(btn[0] if btn else None))
    shot('01_engine_before')
    if btn:
        pi.tap(btn[1]['cx'], btn[1]['cy'], wait=3.0)
        ok = False
        for i in range(45):
            time.sleep(2)
            xml2 = pi.dump('asset_wait_%02d' % i)
            if 'assetVersion 8' in '\n'.join(texts(xml2)):
                ok = True
                break
        log('assetVersion 8 出现 = %s' % ok)
        shot('02_engine_after_asset')
    else:
        log('未找到资产按钮（可能已是 8 或按钮在别处）')

    # 2) 推夹具
    pi.sh('mkdir', '-p', REMOTE_DIR)
    r = subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', FIXTURE, REMOTE],
                       capture_output=True, timeout=120)
    log('推送夹具 rc=%d' % r.returncode)

    # 3) 设置 → extensions 编辑器登记
    goto_rail('设置')
    scroll_top('set_top')
    row, _, idx = scan_down('extensions（本地扩展路径）', 'set_ext')
    log('extensions 行 = %s（第 %d 屏）' % (bool(row), idx))
    if not row:
        raise SystemExit('STAGE0-FAIL: extensions 行未找到')
    pi.tap(row['cx'], row['cy'], wait=2.0)
    xml = pi.dump('ext_editor')
    fields = [n for n in pi.nodes(xml) if (n.get('class') or '').endswith('EditText')]
    if not fields:
        raise SystemExit('STAGE0-FAIL: 编辑器未找到')
    pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
    pi.sh('input', 'text', REMOTE)
    time.sleep(0.6)
    pi.sh('input', 'keyevent', '111')
    time.sleep(0.8)
    save = find(pi.dump('ext_save'), '保存', clickable=True)
    if not save:
        raise SystemExit('STAGE0-FAIL: 保存未找到')
    pi.tap(save[0]['cx'], save[0]['cy'], wait=2.0)
    goto_rail('设置')
    scroll_top('set_chk')
    row2, _, _ = scan_down('extensions（本地扩展路径）', 'set_chk2')
    log('登记后 = ' + repr((row2.get('content-desc') or '').replace('\n', '/') if row2 else None))

    # 4) 启动引擎
    xml = goto_rail('引擎')
    if not has(xml, '运行中'):
        btn = find(xml, '启动引擎', clickable=True) or find(xml, '强制重启', clickable=True)
        if btn:
            pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
    ok = False
    for i in range(45):
        time.sleep(2)
        x = pi.dump('engine_wait_%02d' % i)
        ts = texts(x)
        if any('运行中' in t and '前台 Service' in t for t in ts):
            ok = True
            break
        if any('引擎异常' in t for t in ts):
            break
    log('引擎运行中 = %s' % ok)
    shot('03_engine_running')
    if not ok:
        log('引擎未起来；引擎卡 = ' + repr([t for t in texts(pi.dump('engine_fail')) if '扩展' in t][:1]))
        raise SystemExit('STAGE0-FAIL: 引擎未能运行（jiti 修复未生效？）')

    # 5) /uidemo2
    goto_rail('聊天')
    x = pi.dump('chat')
    comp = [n for n in pi.nodes(x) if (n.get('class') or '').endswith('EditText')]
    if not comp:
        raise SystemExit('STAGE0-FAIL: composer 未找到')
    pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
    pi.sh('input', 'text', '/uidemo2')
    time.sleep(0.5)
    pi.sh('input', 'keyevent', '66')
    time.sleep(6)
    pi.sh('input', 'keyevent', '111')
    time.sleep(0.6)
    # 回引擎页读扩展卡
    x = goto_rail('引擎')
    card = [t for t in texts(x) if ('TITLE-MARKER' in t or 'W1-line' in t or 'K1-状态' in t)]
    log('写入后引擎卡 = ' + repr(card[:3]))
    shot('04_card_written')
    # 回聊天点取消
    goto_rail('聊天')
    xc = pi.dump('chat_confirm')
    cancel = find(xc, '取消', clickable=True)
    log('取消按钮 = %s' % bool(cancel))
    if cancel:
        pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
    time.sleep(5)
    x = goto_rail('引擎')
    cleared = [t for t in texts(x) if ('TITLE-MARKER' in t or 'W1-line' in t or 'K1-状态' in t)]
    log('清除后引擎卡 = ' + repr(cleared[:3]))
    shot('05_card_cleared')

    # 6) 清理：清空编辑器 + 删夹具
    goto_rail('设置')
    scroll_top('clean_top')
    row, _, _ = scan_down('extensions（本地扩展路径）', 'clean_ext')
    if row:
        pi.tap(row['cx'], row['cy'], wait=2.0)
        fields = [n for n in pi.nodes(pi.dump('clean_editor'))
                  if (n.get('class') or '').endswith('EditText')]
        if fields:
            pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
            for _ in range(160):
                pi.sh('input', 'keyevent', 'KEYCODE_DEL')
            pi.sh('input', 'keyevent', '111')
            time.sleep(0.8)
            s = find(pi.dump('clean_save'), '保存', clickable=True)
            if s:
                pi.tap(s[0]['cx'], s[0]['cy'], wait=2.0)
    subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm', '-rf', REMOTE_DIR],
                   capture_output=True, timeout=60)
    log('清理完成（编辑器已清空 + 夹具已删）')
    log('== 阶段0 结束 ==')


if __name__ == '__main__':
    main()
