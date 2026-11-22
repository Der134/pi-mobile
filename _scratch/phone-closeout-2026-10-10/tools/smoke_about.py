"""设置页滚到底：抓「关于」卡版本串（装机复核第二证据）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

ph.assert_foreground('settings-scroll')
for i in range(14):
    xml = ph.dump(f'set_scroll_{i:02d}')
    hits = ph.find(xml, 'v1.2.36')
    if hits:
        ph.log(f'[smoke] 设置页第 {i} 屏命中 v1.2.36: {hits[0]["box"]} text={hits[0].get("text")!r}')
        img = ph.shot('05_settings_about', tag='smoke')
        ph.log(f'[smoke] about 截图 nonwhite={ph.nonwhite(img)}')
        break
    ph.swipe(720, 2400, 720, 900, ms=400, wait=0.9)
else:
    ph.log('[smoke] 设置页滚 14 屏未见 v1.2.36 文本（用 dumpsys 已证版本）')
