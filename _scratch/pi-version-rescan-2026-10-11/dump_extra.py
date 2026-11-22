# -*- coding: utf-8 -*-
"""导出额外发现的陈旧锚点上下文。"""
import io, os

ROOT = r"F:\workspace\pi-mobile"
OUT = os.path.join(ROOT, r"_scratch\pi-version-rescan-2026-10-11", "extra-stale.txt")

TARGETS = [
    ("pipocket/README.md", 40, 52),
    ("pipocket/docs/acceptance.md", 74, 82),
]
buf = []
for rel, a, b in TARGETS:
    path = os.path.join(ROOT, rel.replace("/", os.sep))
    txt = io.open(path, "r", encoding="utf-8", newline="").read().split("\n")
    buf.append("===== %s : %d-%d =====" % (rel, a, b))
    for i in range(a, min(b, len(txt)) + 1):
        buf.append("[%d] %s" % (i, txt[i - 1]))
    buf.append("")
io.open(OUT, "w", encoding="utf-8", newline="").write("\n".join(buf))
print("written", OUT)
