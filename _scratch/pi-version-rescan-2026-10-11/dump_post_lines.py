# -*- coding: utf-8 -*-
import io, os
ROOT = r"F:\workspace\pi-mobile"
OUT = os.path.join(ROOT, r"_scratch\pi-version-rescan-2026-10-11", "post-edit-lines.txt")
TARGETS = [
    ("RESEARCH.md", ["现状校正", "已更正（2026-10-11", "当前 = 1.1.0", "复核值 1.0.4", "1.0.4 / 1.1.0 是否仍成立"]),
    ("DECISIONS.md", ["历史序列：**2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10**", "2026-10-11 实测 = **10**", "D28 模型选择"]),
    ("LESSONS.md", ["该次事故时点实际", "自 v1.3.0 起恒为 10"]),
    ("UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md", ["assetVersion **10**", "已更正（2026-10-11"]),
    ("pipocket/README.md", ["pi **1.1.0**", "当前交付 **v1.3.0", "pipocket-v1.3.0-arm64-release.apk"]),
    ("pipocket/docs/acceptance.md", ["时点值 = 5", "v1.1.15 时点实测"]),
]
buf = []
for rel, pats in TARGETS:
    txt = io.open(os.path.join(ROOT, rel.replace("/", os.sep)), "r", encoding="utf-8", newline="").read().split("\n")
    buf.append("===== %s =====" % rel)
    for p in pats:
        hit = next(((i, l) for i, l in enumerate(txt, 1) if p in l), None)
        if hit:
            buf.append("[%d] pat=%s" % (hit[0], p))
            buf.append("     %s" % hit[1].strip()[:160])
        else:
            buf.append("MISS   pat=%s" % p)
    buf.append("")
io.open(OUT, "w", encoding="utf-8", newline="").write("\n".join(buf))
print("ok")
