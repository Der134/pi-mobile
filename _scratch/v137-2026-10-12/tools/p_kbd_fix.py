# -*- coding: utf-8 -*-
"""手机：验证「打字时输入框贴键盘」（v1.3.7 修 main.dart 底部导航占位）。

判据：① 键盘弹起时底部导航不可见；② 输入框底边与键盘顶边之间只剩少量内边距（不再多出一个导航条高度）。
输出：<OUT>/p_kbd_fix.txt + shots_phone/kbd_*.png
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v137-2026-10-12'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots_phone')
os.makedirs(ph.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def main():
    log('=== 键盘空隙验证 %s ===' % time.strftime('%H:%M:%S'))
    ph.sh('am', 'force-stop', 'com.pipocket.pipoc')
    time.sleep(1.5)
    ph.sh('am', 'start', '-n', 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity')
    time.sleep(5.0)
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门')
        return
    # 先记录键盘未弹起时的状态（底部导航应在）
    xml0 = ph.dump('kbd_before')
    nav_before = [((n.get('content-desc') or '') + (n.get('text') or '')).strip().replace('\n', ' | ')[:20]
                  for n in ph.nodes(xml0)
                  if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() in ('引擎', '会话', '聊天', '设置')]
    log('键盘未弹起：底部导航项 = %r' % nav_before)
    img0 = ph.shot('kbd_before.png')
    # 点输入框 → 弹键盘
    comp = next((n for n in ph.nodes(xml0) if 'EditText' in (n.get('class') or '')), None)
    if comp is None:
        log('FAIL: 无 composer')
        return
    log('composer box = %s' % (comp['box'],))
    ph.tap(comp['cx'], comp['cy'], 2.0)
    img1 = ph.shot('kbd_after.png')
    xml1 = ph.dump('kbd_after')
    comp1 = next((n for n in ph.nodes(xml1) if 'EditText' in (n.get('class') or '')), None)
    log('键盘弹起后 composer box = %s' % ((comp1['box'] if comp1 else None),))
    nav_after = [((n.get('content-desc') or '') + (n.get('text') or '')).strip().replace('\n', ' | ')[:20]
                 for n in ph.nodes(xml1)
                 if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() in ('引擎', '会话', '聊天', '设置')]
    log('键盘弹起后：底部导航项 = %r（期望为空 = 已隐藏）' % nav_after)
    log('截图：kbd_before.png / kbd_after.png（nonwhite %.4f / %.4f）'
        % (ph.nonwhite(img0), ph.nonwhite(img1)))
    log('IME = %s' % ph.sh('settings', 'get', 'secure', 'default_input_method').strip())
    with io.open(os.path.join(OUT, 'p_kbd_fix.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
