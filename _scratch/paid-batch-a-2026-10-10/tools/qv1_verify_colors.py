# ruff: noqa
"""QV1（v1.2.34 颜色更正真机复核）：6 套主题各拍「聊天 4pane + 引擎页」两张。

流程：rail 设置 → 外观 → 选择主题 → pick(num) → 关闭 → rail 聊天（截图）→ rail 引擎（截图）。
"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools')
import tp  # noqa
import pi  # noqa  # pyright: ignore[reportMissingImports]

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qv1.txt'
THEMES = [(1, 'bento'), (4, 'neubrutalism'), (15, 'organic'), (18, 'aurora'), (20, 'skeuomorphic'),
          (21, 'pipoc')]


def nav_tap(label, tries=3):
    for _ in range(tries):
        xml = tp.dump('qv1_nav')
        for n in pi.nodes(xml):
            blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
            if n.get('clickable') == 'true' and label in blob:
                pi.tap(n['cx'], n['cy'], 1.4)
                return True
        time.sleep(0.6)
    return False


def open_picker():
    if not nav_tap('设置', 3):
        return 'no-settings'
    time.sleep(0.8)
    if not nav_tap('外观', 3):
        return 'no-appearance'
    time.sleep(0.9)
    if not nav_tap('选择主题', 3):
        return 'no-pick-theme'
    return 'ok'


def pick(num):
    want = '%02d ' % num
    for i in range(6):
        for n in pi.nodes(tp.dump('qv1_p%d' % i)):
            b = ((n.get('content-desc') or '') + (n.get('text') or '')).replace('&#10;', ' ').replace('\n', ' ')
            if n.get('clickable') == 'true' and b.startswith(want):
                pi.tap(n['cx'], n['cy'], 2.0)
                return b[:30]
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.7)
    return None


def close_picker():
    xml = tp.dump('qv1_close')
    for n in pi.nodes(xml):
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if n.get('clickable') == 'true' and '关闭' in blob:
            pi.tap(n['cx'], n['cy'], 1.4)
            return True
    return False


L = ['=== QV1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S')]
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
    time.sleep(1.5)
L.append('focus=%s size=%s' % (pi.focused(), pi.shot_size()))

for num, tid in THEMES:
    st = open_picker()
    got = None
    if st == 'ok':
        got = pick(num)
        time.sleep(1.3)
        close_picker()
    else:
        L.append('%2d %-13s open_picker=%s' % (num, tid, st))
        continue
    time.sleep(0.8)
    chat_ok = nav_tap('聊天', 3)
    time.sleep(2.0)
    img, p = tp.shot('qv1_%s_chat' % tid)
    nw = pi.nonwhite(img)
    L.append('%2d %-13s 卡片=%r 聊天=%s 尺寸=%s 非白=%.4f' % (num, tid, got, chat_ok, img.size, nw))
    eng_ok = nav_tap('引擎', 3)
    time.sleep(2.0)
    img2, p2 = tp.shot('qv1_%s_engine' % tid)
    L.append('   引擎=%s 尺寸=%s 非白=%.4f' % (eng_ok, img2.size, pi.nonwhite(img2)))

# 收尾：回 21 pipoc（默认亮），回引擎页，恢复自动旋转
if open_picker() == 'ok':
    pick(21)
    time.sleep(1.0)
    close_picker()
nav_tap('引擎', 2)
pi.restore_rotation()
L.append('收尾：21 pipoc；accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
print('\n'.join(L).encode('ascii', 'replace').decode('ascii'))
