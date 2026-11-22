import io

P = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\pz3_portrait_sweep.py'
s = io.open(P, encoding='utf-8').read()

old = """def open_picker():
    # 若已有选择器开着（上一次迭代残留/标定残留），先关掉，否则 rail 点不动
    tap_exact('关闭', 'pz3_pre_close')
    time.sleep(1.0)
    tap_exact('设置', 'pz3_set')
    time.sleep(1.4)
    return tap_exact('选择主题', 'pz3_sel') is not None"""

new = """def find_scroll(text, tag, tries=4, dy=650):
    \"\"\"在视口内找文本并点；找不到就向上滚动再找（设置页较长，入口可能在折叠下方）。\"\"\"
    for i in range(tries):
        hit = tap_exact(text, tag + str(i))
        if hit is not None:
            return hit
        pi.swipe(1070, 2300, 1070, 2300 - dy, 300, 1.0)
        time.sleep(0.9)
    return None


def open_picker():
    # 若已有选择器开着（上一次迭代残留/标定残留），先关掉，否则 rail 点不动
    tap_exact('关闭', 'pz3_pre_close')
    time.sleep(1.0)
    if find_scroll('选择主题', 'pz3_sel_direct', tries=2) is not None:
        return True
    tap_exact('设置', 'pz3_set')
    time.sleep(1.5)
    if find_scroll('选择主题', 'pz3_sel') is not None:
        return True
    # 兜底：可能停在别的 rail 页 ⇒ 回设置再滚
    tap_exact('设置', 'pz3_set2')
    time.sleep(1.5)
    return find_scroll('选择主题', 'pz3_sel2') is not None"""

assert old in s, 'anchor missing'
s = s.replace(old, new, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('open_picker 改为滚动查找')
