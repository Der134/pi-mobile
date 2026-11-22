import io
import re

T = io.open(r'F:\workspace\pi-mobile\pipocket\app\lib\ui\tokens.dart', encoding='utf-8').read()
lines = T.split('\n')

print('=== tokens.dart 里所有 shadow 相关赋值 ===')
for i, l in enumerate(lines):
    if re.search(r'shadow', l) and not l.strip().startswith('///'):
        print('  %4d: %s' % (i + 1, l.strip()[:130]))

print()
print('=== PiTokens.of / scope / copyWith 定义位置 ===')
for i, l in enumerate(lines):
    if re.search(r'static PiTokens of|static .*scope|PiTokens copyWith|factory PiTokens', l):
        print('  %4d: %s' % (i + 1, l.strip()[:130]))

print()
print('=== 谁调用 copyWith（可能清阴影） ===')
import glob
for f in glob.glob(r'F:\workspace\pi-mobile\pipocket\app\lib\**\*.dart', recursive=True):
    s = io.open(f, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r'copyWith\(([^)]{0,120})', s):
        if 'shadow' in m.group(1):
            print('  %s: %s' % (f.split('lib\\')[-1], m.group(0)[:120]))
