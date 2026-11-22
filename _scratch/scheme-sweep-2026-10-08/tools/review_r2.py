# -*- coding: utf-8 -*-
"""review.py 的包装：R1–R4 产出落到 `<NN>-<id>/review-<phase>/`，**保留历史轮次**。

用法：python review_r2.py <NN> [phase]      phase 默认 r2
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

N = sys.argv[1]
PHASE = sys.argv[2] if len(sys.argv) > 2 else 'r2'
sys.argv = ['review.py', N, PHASE]

_spec = importlib.util.spec_from_file_location('_review', os.path.join(HERE, 'review.py'))
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

OUT = os.path.join(m.pi.outdir(int(N)), 'review-' + PHASE)
os.makedirs(OUT, exist_ok=True)
m.outdir = lambda: OUT
print(m.R1())
print(m.R2())
print(m.R3())
print(m.R4())
