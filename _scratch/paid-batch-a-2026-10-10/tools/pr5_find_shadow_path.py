import io
import re

APP = r'F:\workspace\pi-mobile\pipocket\app\lib'


def show(path, patterns, limit=6):
    s = io.open(APP + '\\' + path, encoding='utf-8').read().split('\n')
    print('\n=== %s ===' % path)
    for pat in patterns:
        n = 0
        for i, l in enumerate(s):
            if re.search(pat, l):
                print('  %4d: %s' % (i + 1, l.strip()[:120]))
                n += 1
                if n >= limit:
                    break


# sessions 卡的容器与阴影
show(r'ui\sessions_page.dart', [r'BoxShadow', r'BoxDecoration', r'class _\w*Card', r'PiCard\('], 8)
# token 构造里 shadow 相关（是否有 dark 分支清空）
show(r'ui\tokens.dart', [r'_shadows\(', r'shadow =', r'shadow,', r'effectiveDark \?'], 12)
# 引擎页 PiCard 是否带 shadow 参数
show(r'ui\engine_page.dart', [r'PiCard\(', r'shadow:'], 8)
