# 第 2~5 遍：抓取 4 个区域并生成「渲染图 vs 真机」对照图（自动定位，避免坐标误差）
import subprocess
import time
from PIL import Image

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
D = r'F:\workspace\pi-mobile\_scratch\pixel-2026-10-08'
R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'


def sh(*args):
    subprocess.run([ADB, '-s', T, 'shell', *args], capture_output=True)


def shot(name):
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', D + '\\' + name], capture_output=True)
    sh('rm', '/sdcard/s.png')
    return Image.open(D + '\\' + name).convert('RGB')


def band(img, y0, y1, x0, x1):
    return img.crop((x0, y0, x1, y1))


ren4 = Image.open(R + r'\pipoc_tablet_wide_4pane.png').convert('RGB')
renE = Image.open(R + r'\pipoc_tablet_wide_engine.png').convert('RGB')
renP = Image.open(R + r'\pipoc_tablet_portrait.png').convert('RGB')

# 1) 打开有内容的会话（列表第 4 项 hi 附近）
sh('input', 'tap', '460', '980'); time.sleep(4)
chat = shot('p2_chat.png')
# 2) 引擎页
sh('input', 'tap', '80', '330'); time.sleep(3)
eng = shot('p5_engine.png')
# 3) 设置页
sh('input', 'tap', '80', '765'); time.sleep(3)
setg = shot('p5_settings.png')


def pair(render_img, rbox, dev_img, dbox, out, w=1266, h=None):
    rc = render_img.crop(rbox)
    dc = dev_img.crop(dbox)
    sh_ = 92 if h is None else h
    rc = rc.resize((w, sh_))
    dc = dc.resize((w, sh_))
    c = Image.new('RGB', (w, sh_ * 2 + 12), (255, 255, 255))
    c.paste(rc, (0, 0)); c.paste(dc, (0, sh_ + 12))
    c.save(D + '\\' + out)


# 消息区（渲染：x352..985, y100..660 ／ 真机：×2.5）
pair(ren4, (352, 100, 985, 660), chat, (880, 250, 2462, 1650), 'p2_messages.png', h=200)
# 引擎栏（渲染：x975..1280, y20..840）
pair(ren4, (975, 20, 1280, 840), chat, (2437, 50, 3200, 2100), 'p5_pane.png', h=240)
# 引擎页（渲染：x0..1280, y0..854）
pair(renE, (0, 0, 1280, 854), eng, (0, 0, 3200, 2136), 'p5_engine.png', h=240)
# 设置页（渲染 portrait：x0..854, y0..1280）
pair(renP, (0, 0, 854, 1280), setg, (0, 0, 3200, 2136), 'p5_settings.png', h=240)
print('montages ready')
