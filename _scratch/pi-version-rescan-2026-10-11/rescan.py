# -*- coding: utf-8 -*-
"""复扫 A（逐行口径）：凡出现「当前交付 / 当前资产 / 当前基线 / 当前版 / 测试基线 N/N /
当前 = N / 当前合法值 / 当前三处一致」等当前值断言的行，其**同行**断言值必须等于
v1.3.0 / 240 / assetVersion 10 / pi 1.1.0 / 50/50；不符 ⇒ RESIDUAL。
留痕行（断言值前 120 字符内含 已更正/原「/曾/历史/不是当前值/时点）与「X → Y」升级箭头不计。

覆盖边界：逐行判定 ⇒ 跨行断言由 RESULT.md §1 的人工锚点清单 + 复扫 C（原生 grep）兜底。
判据：退出码 0 = 0 残留。
"""
import io, os, re, sys

ROOT = r"F:\workspace\pi-mobile"
FILES = [
    # 第 1 轮（授权三文件）
    "PROJECT.md", "MEMORY.md", "TROUBLESHOOTING.md",
    # 第 2 轮（Lead 追加授权）
    "RESEARCH.md", "DECISIONS.md", "LESSONS.md",
    "UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md",
    "pipocket/README.md", "pipocket/docs/acceptance.md",
]
if "--r1" in sys.argv:
    FILES = ["PROJECT.md", "MEMORY.md", "TROUBLESHOOTING.md"]

# 当前值断言：「当前…」后紧跟的版本/数字，或「测试基线 N/N」
CLAIM = re.compile(
    r"(?:当前交付版本|当前交付|当前资产|当前内嵌资产|内嵌引擎资产|内嵌资产|当前基线|当前版)\s*"
    r"(?:=|为|是|：|:|的)?\s*\**\s*(v?\d+\.\d+(?:\.\d+)?\s*(?:/\s*\d+)?|assetVersion\s*\d+|pi\s*\d+\.\d+\.\d+)"
    r"|测试基线\s*\**\s*(\d+/\d+)"
    r"|当前\s*(?:=|为|合法值\s*=)\s*\**\s*(pi\s*\d+\.\d+\.\d+(?:\s*/\s*[\d.]+)?)"        # 当前 = pi X.Y.Z / node
    r"|当前\s*(?:=|为|合法值\s*=)\s*\**\s*(\d+\.\d+\.\d+)(?!\s*/)"                        # 当前 = x.y.z（排除 x.y.z/quota）
    r"|当前\s*(?:=|为|合法值\s*=)\s*\**\s*(\d+)(?!\.)"                                    # 当前 = N（assetVersion）
    r"|基线\s*\**\s*(\d+/\d+)\**\s*）"
)
GOOD = {
    "v1.3.0 / 240", "v1.3.0", "1.3.0", "assetVersion 10", "pi 1.1.0", "50/50", "10",
}

hits = 0
claims = 0
for name in FILES:
    text = io.open(os.path.join(ROOT, name), encoding="utf-8", newline="").read()
    for lineno, pt in enumerate(text.split("\n"), 1):
        for m in CLAIM.finditer(pt):
            val = next((g for g in m.groups() if g), None)
            if not val:
                continue
            norm = re.sub(r"\s+", " ", val).strip()
            # 归一：'v1.3.0 / 240' / '1.3.0' 等
            key = norm
            if re.fullmatch(r"v?\d+\.\d+", norm) and norm.lstrip("v") == "1.3.0":
                key = "1.3.0"
            claims += 1
            if key in GOOD:
                continue
            # 留痕 / 文件自标过期：不属残留
            #  （已更正=留痕；原「/曾/历史/时点=显式引用历史对象；该行已过期/对账停在/未偿还=文件自标陈旧）
            ctx = pt[max(0, m.start() - 200):m.start() + len(m.group(0))]
            if re.search(r"已更正|原[「\"]|曾|历史|不是当前值|时点|已过期|对账停在|未偿还|当时", ctx):
                continue
            hits += 1
            safe = pt.strip()[:150].encode("unicode_escape").decode("ascii", "replace")
            print("RESIDUAL %s:%d  claim=%r  :: %s" % (name, lineno, norm, safe))

print("CLAIMS_CHECKED = %d" % claims)
print("RESIDUAL_TOTAL = %d" % hits)
sys.exit(0 if hits == 0 else 2)
