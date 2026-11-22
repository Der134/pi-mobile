# -*- coding: utf-8 -*-
"""复扫（grep 口径）：逐行列出每个文件里出现「当前值标记 + 旧值/新值」的行，并标注判定。
判定 = OK(该行含 历史/已更正/时点/不是当前值 留痕 或 已为 v1.3.0/240/assetVersion 10)
       / CHECK(需人工看) 。
"""
import io, os, re, sys

ROOT = r"F:\workspace\pi-mobile"
FILES = [
    "PROJECT.md", "MEMORY.md", "TROUBLESHOOTING.md",
    "RESEARCH.md", "DECISIONS.md", "LESSONS.md",
    "UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md",
    "pipocket/README.md", "pipocket/docs/acceptance.md",
]
if "--r1" in sys.argv:
    FILES = ["PROJECT.md", "MEMORY.md", "TROUBLESHOOTING.md"]

TOKENS = re.compile(r"当前交付|当前资产|当前基线|当前版|测试基线|当前\s*=|当前合法值|当前三处一致|内嵌引擎资产|内嵌资产|assetVersion|当前口径")
OLD = re.compile(r"v1\.2\.(36|49|50)|assetVersion\s*(7|8|9)\b|pi\s*1\.0\.4|46/46|49/49")
NEW = re.compile(r"v1\.3\.0|assetVersion\s*10|pi\s*1\.1\.0|50/50")
MARK = re.compile(r"历史|已更正|时点|不是当前值|上一代|旧值|示例为历史值|曾|原[「\"]|本轮未升|本轮未动|已过期|对账停在|未偿还|资产仍|仍未升")
# 升级箭头：旧值 → 新值（断言当前值 = 右值，不属残留）
ARROW = re.compile(r"(?:pi\s*)?(?:v?\d+\.\d+(?:\.\d+)?|assetVersion\s*\d+)\s*(?:→|->)\s*(?:pi\s*)?(?:assetVersion\s*\d+|v?\d+\.\d+(?:\.\d+)?|\d+)")

# 小节级时点作用域：`## 15. v1.1.15 …（phase-90, 2026-10-08）` / `## 57. …（phase-151, 2026-10-11, v1.2.38 / 227 …）`
SCOPE = re.compile(r"^#{1,3}\s+\S.*(?:v\d+\.\d+\.\d+|phase-\d+|20\d\d-\d\d-\d\d)")

lines_hit = 0
for name in FILES:
    txt = io.open(os.path.join(ROOT, name), encoding="utf-8", newline="").read().split("\n")
    print("===== %s =====" % name)
    scoped = None                      # 当前所处小节的时点标签（None = 非时点小节）
    for i, ln in enumerate(txt, 1):
        if SCOPE.match(ln):
            scoped = ln.strip()[:70]
        if not TOKENS.search(ln):
            continue
        if MARK.search(ln) or (scoped and OLD.search(ln)):
            verdict = "OK"             # 留痕 / 处于带日期的历史小节内
        elif ARROW.search(ln) and NEW.search(ln):
            verdict = "OK"             # 「旧 → 新（新 = 当前）」的迁移表述
        elif NEW.search(ln) and not OLD.search(ln):
            verdict = "OK"
        elif OLD.search(ln):
            verdict = "CHECK"
        else:
            continue
        lines_hit += 1
        safe = ln.strip().encode("unicode_escape").decode("ascii")
        print("%s  %s:%d  %s" % (verdict, name, i, safe[:190]))
print("LINES_REPORTED = %d" % lines_hit)
