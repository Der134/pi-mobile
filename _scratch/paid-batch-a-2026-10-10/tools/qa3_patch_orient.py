import io

P = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\qa2_verify_repaint.py'
s = io.open(P, encoding='utf-8').read()

old = """def find_scroll(text, tag, tries=4, dy=650):
    for i in range(tries):
        hit = tap_exact(text, tag + str(i))
        if hit is not None:
            return hit
        pi.swipe(1070, 2300, 1070, 2300 - dy, 300, 1.0)
        time.sleep(0.9)
    return None"""

new = """def find_scroll(text, tag, tries=5):
    \"\"\"按当前方向选滑动坐标：竖屏 2136×3200 在内容列中部；横屏 3200×2136 在右半区中部。\"\"\"
    for i in range(tries):
        hit = tap_exact(text, tag + str(i))
        if hit is not None:
            return hit
        if pi.shot_size() == (2136, 3200):
            pi.swipe(1070, 2300, 1070, 1600, 300, 1.0)
        else:
            pi.swipe(2600, 1800, 2600, 900, 300, 1.0)
        time.sleep(0.9)
    return None"""

assert old in s, 'anchor missing'
s = s.replace(old, new, 1)

# 顺带：pick() 的滚动坐标也按方向
old2 = """        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.8)
    return None"""
new2 = """        if pi.shot_size() == (2136, 3200):
            pi.swipe(1070, 2500, 1070, 1500, 300, 1.0)
        else:
            pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.8)
    return None"""
assert old2 in s, 'anchor2 missing'
s = s.replace(old2, new2, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('find_scroll / pick 已按方向自适应')
