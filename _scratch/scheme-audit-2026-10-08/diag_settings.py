# 诊断：设置页如何到达「外观 → 选择主题」
import io
import re
import subprocess
import time

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'


def sh(*a, timeout=60):
    return subprocess.run([ADB, '-s', T, 'shell', *a], capture_output=True, timeout=timeout).stdout.decode('utf-8', 'ignore')


def texts():
    sh('uiautomator', 'dump', '/sdcard/ui.xml')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/ui.xml', OUT + r'\ui.xml'], capture_output=True)
    xml = io.open(OUT + r'\ui.xml', encoding='utf-8', errors='ignore').read()
    out = []
    for m in re.finditer(r'text="([^"]{1,30})"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        x1, y1, x2, y2 = map(int, m.groups()[1:])
        out.append((m.group(1), (x1 + x2) // 2, (y1 + y2) // 2))
    return out


sh('am', 'force-stop', 'com.pipocket.pipoc')
time.sleep(1)
sh('am', 'start', '-n', 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity')
time.sleep(9)
sh('input', 'tap', '80', '765')
time.sleep(2.5)
t = texts()
print('设置页可见文本：', [x[0] for x in t][:40])
for name in ('外观', '选择主题', '关于', 'MCP 协议生态'):
    hit = [x for x in t if name in x[0]]
    print(name, '→', hit)

# 在内容区滚动，找「选择主题」
for i in range(6):
    sh('input', 'swipe', '1600', '1700', '1600', '700', '350')
    time.sleep(0.8)
    t = texts()
    hit = [x for x in t if '选择主题' in x[0] or x[0].strip() == '外观']
    if hit:
        print('滚动 %d 次后命中：' % (i + 1), hit)
        break
else:
    print('滚动 6 次仍未命中')
