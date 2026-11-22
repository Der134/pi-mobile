# ruff: noqa
"""PW3（v1.2.36 收尾）：删除 pw2 导入的 A3 夹具会话 + 清理 /sdcard 夹具 + 复检设备状态。"""
import io
import time

import tp  # pyright: ignore[reportMissingImports]
import pi  # pyright: ignore[reportMissingImports]
import w2_walkthrough as W  # pyright: ignore[reportMissingImports]

RAIL_SESSIONS = (95, 463)
L = []


def log(m):
    L.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def delete_session(key):
    pi.tap(*RAIL_SESSIONS, 1.6)
    xml = pi.dump('pw3_sessions')
    tgt = None
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if key in d:
            tgt = nd
            break
    if tgt is None:
        return 'not-found'
    long_press(tgt['cx'], tgt['cy'])
    ok, _ = W.tap_label('删除会话', region=(600, 200, 3200, 2200))
    if not ok:
        return 'no-menu'
    time.sleep(1.2)
    ok2, _ = W.tap_label('删除', region=(600, 200, 3200, 2200), maxarea=900 * 200)
    time.sleep(1.6)
    return 'deleted' if ok2 else 'no-confirm'


log('=== PW3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
    time.sleep(1.2)

# ① 删导入会话（标题取夹具首条用户消息）
r = delete_session('Part 1 of the A3')
if r == 'not-found':
    r = delete_session('A3 context')
log('删除 A3 夹具会话 -> %s' % r)

# ② 夹具文件清理
pi.sh('rm', '-f', '/sdcard/Download/a3big.jsonl')
log('fixture removed: %r' % pi.sh('ls', '/sdcard/Download/a3big.jsonl').strip())

# ③ 复检：会话数 + 引擎 + 主题
pi.tap(*RAIL_SESSIONS, 2.0)
xml = pi.dump('pw3_after')
cards = [nd for nd in pi.clickables(xml)
         if '工作区' in (nd.get('content-desc') or '') or '·' in (nd.get('content-desc') or '')]
log('会话页可点卡片抽样=%d' % len(cards))
titles = []
for nd in pi.nodes(xml):
    d = (nd.get('content-desc') or '').replace('&#10;', ' ')
    if '时' in d and ('·' in d or d.startswith('Part') or d.startswith('please') or d.startswith('say')):
        titles.append(d[:40])
log('卡片标题抽样=%s' % titles[:8])
W.shot('pw3_after_cleanup')

pi.tap(95, 310, 2.0)
ts = [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
      for nd in pi.nodes(pi.dump('pw3_engine'))]
log('引擎页：%s' % [x[:60] for x in ts if '引擎' in x or '会话' in x][:4])
log('accel=%s focus=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(), pi.focused()))
pi.restore_rotation()
log('done')

io.open(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pw3_cleanup.txt', 'w', encoding='utf-8').write('\n'.join(L))
