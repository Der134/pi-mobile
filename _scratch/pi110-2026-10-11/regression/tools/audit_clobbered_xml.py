# -*- coding: utf-8 -*-
"""盘点：pi110-2026-10-11/shots 下被干跑桩**误覆盖**的 XML 证据（自测③ 事故取证）。

判据：文件字节不再以 `<?xml` 或 `<hierarchy` 开头 ⇒ 被 PNG 字节覆盖。
"""
import glob
import io
import os

P = r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11\shots'
bad, ok = [], []
for p in sorted(glob.glob(os.path.join(P, '*.xml'))):
    head = io.open(p, 'rb').read(64)
    (ok if (b'<?xml' in head or b'<hierarchy' in head) else bad).append(
        (os.path.basename(p), os.path.getsize(p)))
print('== 被覆盖（坏）%d 个 ==' % len(bad))
for n, s in bad:
    print('  %-28s %d B  head=%r' % (n, s, io.open(os.path.join(P, n), 'rb').read(8)))
print('== 完好 %d 个 ==' % len(ok))
for n, s in ok:
    print('  %-28s %d B' % (n, s))
