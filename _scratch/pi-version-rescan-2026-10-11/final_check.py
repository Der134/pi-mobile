# -*- coding: utf-8 -*-
"""终检：三份文件的事实值、留痕、行尾。"""
import io, os

ROOT = r"F:\workspace\pi-mobile"
FILES = ["PROJECT.md", "MEMORY.md", "TROUBLESHOOTING.md"]

FACTS = ["v1.3.0", "240", "assetVersion 10", "pi 1.1.0", "50/50", "b665962"]
for name in FILES:
    b = io.open(os.path.join(ROOT, name), "rb").read()
    t = b.decode("utf-8")
    print("== %s  bytes=%d  CRLF=%d  LF-only=%d" % (name, len(b), b.count(b"\r\n"), b.count(b"\n") - b.count(b"\r\n")))
    for f in FACTS:
        print("   %-16s %d" % (f, t.count(f)))
    print("   已更正（2026-10-11）: %d" % t.count("已更正（2026-10-11"))
    print("   历史 标记: %d" % t.count("历史"))
