import io

P = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\qa2_verify_repaint.py'
s = io.open(P, encoding='utf-8').read()

# ① find_strip 改为：扫描全图，取**最上面**的高饱和带（避免被滚到下方的彩色卡误判）；但仍优先上半部
old = """def find_strip(im, thr=55):
    x0, x1 = int(im.width * 0.08), int(im.width * 0.95)
    run = None
    for y in range(0, int(im.height * 0.40), 2):
        s = row_sat(im, y, x0, x1)
        if s >= thr and run is None:
            run = y
        elif s < thr and run is not None:
            if y - run >= im.height * 0.02:
                return run, y
            run = None
    return (run, int(im.height * 0.40)) if run is not None else (None, None)"""
new = """def find_strip(im, thr=45):
    \"\"\"返回**最上面**的高饱和行带（要求连续 ≥1.5% 高度）。\"\"\"
    x0, x1 = int(im.width * 0.08), int(im.width * 0.95)
    run = None
    for y in range(0, im.height, 2):
        s = row_sat(im, y, x0, x1)
        if s >= thr and run is None:
            run = y
        elif s < thr and run is not None:
            if y - run >= im.height * 0.015:
                return run, y
            run = None
    return None, None"""
assert old in s, 'anchor find_strip'
s = s.replace(old, new, 1)

# ② 截图前把引擎页滚到顶部（向下滑 3 次）
old2 = """    tap_exact('引擎', 'qa2_eng')
    time.sleep(1.8)
    img = pi.shot('a13h_%s_engine' % tid)"""
new2 = """    tap_exact('引擎', 'qa2_eng')
    time.sleep(1.8)
    # 引擎页可能保留上次滚动位置 ⇒ 先滚回顶部，保证条带在画面顶部（否则会误测到下方的彩色卡）
    for _ in range(3):
        pi.swipe(1600, 600, 1600, 1600, 300, 0.8)
        time.sleep(0.5)
    time.sleep(1.0)
    img = pi.shot('a13h_%s_engine' % tid)"""
assert old2 in s, 'anchor scroll-top'
s = s.replace(old2, new2, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('已修正：条带取最上面高饱和带 + 截图前滚到页顶')
