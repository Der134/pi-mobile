import io

P = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\pz3_portrait_sweep.py'
s = io.open(P, encoding='utf-8').read()

old = """def open_picker():
    tap_exact('设置', 'pz3_set')
    time.sleep(1.4)
    return tap_exact('选择主题', 'pz3_sel') is not None"""
new = """def open_picker():
    # 若已有选择器开着（上一次迭代残留/标定残留），先关掉，否则 rail 点不动
    tap_exact('关闭', 'pz3_pre_close')
    time.sleep(1.0)
    tap_exact('设置', 'pz3_set')
    time.sleep(1.4)
    return tap_exact('选择主题', 'pz3_sel') is not None"""

assert old in s
s = s.replace(old, new, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('已加前置关闭步骤')
