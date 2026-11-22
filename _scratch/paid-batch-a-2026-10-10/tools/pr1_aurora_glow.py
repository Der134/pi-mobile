# -*- coding: utf-8 -*-
"""PR1：从 aurora 稿量取「发光」色（卡缘/按钮外若干像素），用于按稿补绘定值。"""
import io
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\aurora_tablet_wide_4pane.png'
im = p3_to_srgb(R).convert('RGB')
print('size', im.size)


def px(x, y):
    return im.getpixel((x, y))


def hexs(c):
    return '#%02X%02X%02X' % c


def scan(label, pts):
    print('\n==', label)
    for (x, y) in pts:
        print('   (%4d,%4d) %s' % (x, y, hexs(px(x, y))))


# 会话卡（hi 卡）右缘外 / 下缘外
scan('会话卡 1（hi）周围', [(330, 150), (335, 155), (325, 210), (200, 212), (200, 215)])
# 思考过程卡下缘外
scan('思考过程卡下缘外', [(660, 405), (660, 410), (400, 408), (900, 408)])
# MCP 工具卡（品红？）下缘外 / 右缘外
scan('MCP 工具卡周围', [(660, 500), (660, 505), (960, 445), (965, 445)])
# 连通性自检（绿色主键）下缘外
scan('绿色主键下缘外', [(1120, 702), (1120, 706), (1000, 700), (1250, 700)])
# 停止引擎（红）下缘外
scan('停止引擎下缘外', [(1130, 836), (1130, 840), (1000, 835), (1250, 835)])
# AURORA TELEMETRY 卡（紫）
scan('遥测卡周围', [(1130, 500), (1130, 505), (975, 470), (1275, 470)])
# 引擎栏普通卡（运行时）下缘外
scan('引擎运行时卡下缘外', [(1120, 265), (1120, 270), (985, 262)])
