# -*- coding: utf-8 -*-
"""把 pipocket/README.md 中残留的 LF-only 行统一为 CRLF（该文件原为纯 CRLF）。"""
import io, os

p = r"F:\workspace\pi-mobile\pipocket\README.md"
b = io.open(p, "rb").read()
before_lf = b.count(b"\n") - b.count(b"\r\n")
# 先把 CRLF 折叠成 LF，再把所有 LF 展开为 CRLF（等价于统一 CRLF）
t = b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
io.open(p, "wb").write(t)
b2 = io.open(p, "rb").read()
print("before LF-only =", before_lf, "| after LF-only =", b2.count(b"\n") - b2.count(b"\r\n"),
      "| CRLF =", b2.count(b"\r\n"), "| bytes =", len(b2))
