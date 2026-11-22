# -*- coding: utf-8 -*-
"""v1.3.0 / 240 当前值回填：读 edits-round1/2/2b/2c.json（UTF-8）做精确串替换 + 命中计数。

用法：
    python apply_edits.py [edits-xxx.json] [FILE]   # 缺省 = 全部轮次计划；可指定单个计划文件与单文件
示例：
    python apply_edits.py                           # 全部轮次（第 1 轮 27 处 + 第 2 轮 2 处 + 2b 11 处 + 2c 2 处）
    python apply_edits.py edits-round2c.json pipocket/README.md
要求：每个 old 串在目标文件里必须恰好出现 1 次，否则报 FAIL 并**不写盘**（防静默漂移）。
注意：对已回填过的文件重复运行会以 `hits=0` FAIL —— 这是幂等保护，不是错误。
"""
import io, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))

PLANS = [a for a in sys.argv[1:] if a.endswith(".json")] or \
        ["edits-round1.json", "edits-round2.json", "edits-round2b.json", "edits-round2c.json"]

PLAN = {}
for fn in PLANS:
    with io.open(os.path.join(HERE, fn), "r", encoding="utf-8") as f:
        for name, edits in json.load(f).items():
            PLAN.setdefault(name, []).extend(edits)

total = 0
only = next((a for a in sys.argv[1:] if not a.endswith(".json")), None)
for name, edits in PLAN.items():
    if only and name != only:
        continue
    path = os.path.join(ROOT, name)
    with io.open(path, "r", encoding="utf-8", newline="") as f:
        text = f.read()
    for e in edits:
        old, new = e["old"], e["new"]
        hits = text.count(old)
        if hits != 1:
            print("FAIL %s: hits=%d :: %s" % (name, hits, old[:70].replace("\n", "\\n").encode("unicode_escape").decode("ascii", "replace")))
            sys.exit(1)
        text = text.replace(old, new)
        total += 1
        print("OK   %s :: %s" % (name, old[:50].replace("\n", "\\n").encode("unicode_escape").decode("ascii", "replace")))
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
print("TOTAL EDITS = %d" % total)
