# -*- coding: utf-8 -*-
import io, os
ROOT = r"F:\workspace\pi-mobile"
OUT = os.path.join(ROOT, r"_scratch\pi-version-rescan-2026-10-11", "linkcheck.txt")
buf = []
for rel in ("pipocket/README.md", "pipocket/docs/acceptance.md"):
    txt = io.open(os.path.join(ROOT, rel.replace("/", os.sep)), "r", encoding="utf-8", newline="").read().split("\n")
    buf.append("===== %s =====" % rel)
    for i, ln in enumerate(txt, 1):
        if "CHANGELOG" in ln or "依据" in ln:
            buf.append("[%d] %s" % (i, ln))
    buf.append("")
io.open(OUT, "w", encoding="utf-8", newline="").write("\n".join(buf))
print("ok")
