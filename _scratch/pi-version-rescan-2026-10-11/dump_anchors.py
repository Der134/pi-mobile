# -*- coding: utf-8 -*-
"""导出指定文件/行号的精确内容（UTF-8 落盘，供 fit 锚点用）。"""
import io, sys, os

ROOT = r"F:\workspace\pi-mobile"
OUT = os.path.join(ROOT, r"_scratch\pi-version-rescan-2026-10-11", "anchors-dump.txt")

TARGETS = [
    ("RESEARCH.md", [5, 6, 7, 101, 107, 111, 115, 141, 143, 161, 183, 185]),
    ("DECISIONS.md", [99, 100, 548, 559, 575, 583, 592, 594]),
    ("LESSONS.md", [450, 451, 452, 453, 464, 957, 958, 969, 970, 971, 972, 1003, 1004, 1005]),
    ("UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md", [63]),
    ("pipocket/README.md", [20, 48, 132]),
    ("pipocket/docs/acceptance.md", [35, 101, 370, 379]),
]

buf = []
for rel, lines in TARGETS:
    path = os.path.join(ROOT, rel.replace("/", os.sep))
    with io.open(path, "r", encoding="utf-8", newline="") as f:
        txt = f.read().split("\n")
    buf.append("===== %s (total %d lines) =====" % (rel, len(txt)))
    for n in lines:
        if 1 <= n <= len(txt):
            buf.append("[%d] %s" % (n, txt[n - 1]))
        else:
            buf.append("[%d] <out of range>" % n)
    buf.append("")

with io.open(OUT, "w", encoding="utf-8", newline="") as f:
    f.write("\n".join(buf))
print("written:", OUT, "lines:", len(buf))
