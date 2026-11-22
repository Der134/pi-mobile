# -*- coding: utf-8 -*-
import io, os
ROOT = r"F:\workspace\pi-mobile"
OUT = os.path.join(ROOT, r"_scratch\pi-version-rescan-2026-10-11", "check-context.txt")
TARGETS = [
    ("pipocket/docs/acceptance.md", [360, 367, 385, 960, 968, 976, 990, 1088]),
    ("UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md", [60, 63, 66]),
    ("RESEARCH.md", [6, 7, 8, 142, 143, 144]),
]
buf = []
for rel, lines in TARGETS:
    txt = io.open(os.path.join(ROOT, rel.replace("/", os.sep)), "r", encoding="utf-8", newline="").read().split("\n")
    buf.append("===== %s =====" % rel)
    for n in lines:
        if 1 <= n <= len(txt):
            buf.append("[%d] %s" % (n, txt[n - 1][:300]))
    buf.append("")
io.open(OUT, "w", encoding="utf-8", newline="").write("\n".join(buf))
print("ok")
