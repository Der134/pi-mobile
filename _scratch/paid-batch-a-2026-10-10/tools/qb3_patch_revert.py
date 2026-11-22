import io

P = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\qa2_verify_repaint.py'
s = io.open(P, encoding='utf-8').read()

# ① 检测器回退（上半部 + thr55 + 连续≥2%）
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
old = """def find_strip(im, thr=55):
    \"\"\"上半部（≤40% 高）内第一个连续高饱和带（≥2% 高）—— 与 QA1 口径一致。\"\"\"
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
assert new in s, 'anchor detector'
s = s.replace(new, old, 1)

# ② open_picker 加「回聊天再进设置」重试
old2 = """def open_picker():
    tap_exact('关闭', 'qa2_pre')
    time.sleep(0.8)
    if find_scroll('选择主题', 'qa2_sel_d', tries=2) is not None:
        return True
    tap_exact('设置', 'qa2_set')
    time.sleep(1.4)
    return find_scroll('选择主题', 'qa2_sel') is not None"""
new2 = """def open_picker():
    tap_exact('关闭', 'qa2_pre')
    time.sleep(0.8)
    if find_scroll('选择主题', 'qa2_sel_d', tries=2) is not None:
        return True
    for attempt in range(2):
        tap_exact('聊天', 'qa2_chat_retry')
        time.sleep(0.8)
        tap_exact('设置', 'qa2_set')
        time.sleep(1.6)
        if find_scroll('选择主题', 'qa2_sel%d' % attempt) is not None:
            return True
    return False"""
assert old2 in s, 'anchor open_picker'
s = s.replace(old2, new2, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('已回退检测器 + open_picker 加重试')
