# 取 feature 渲染图主按钮的文字色，并据此设定 accentContrast（修对比度门槛失败）
import io
import re

from PIL import Image

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
img = Image.open(r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\feature_tablet_wide_4pane.png').convert('RGB')
sx, sy = img.width / 1280.0, img.height / 854.0
box = (int(985 * sx), int(668 * sy), int(1275 * sx), int(700 * sy))
crop = img.crop(box)
px = crop.load()
dark = min(((sum(px[x, y]), px[x, y]) for x in range(crop.width) for y in range(crop.height)),
           key=lambda t: t[0])[1]
print('feature 主按钮文字色（最暗像素） = #%02X%02X%02X' % dark)

s = io.open(P, encoding='utf-8').read()
m = re.search(r"id:\s*'feature'.*?(?=\n\s*PiThemeSpec\(|\Z)", s, re.S)
blk = m.group(0)
cur = re.search(r'accentContrast:\s*0x([0-9A-Fa-f]{8})', blk)
txt = re.search(r'\btext:\s*0x([0-9A-Fa-f]{8})', blk)
print('当前 feature accentContrast =', cur.group(1) if cur else None, ' text =', txt.group(1) if txt else None)

# 用渲染图实测文字色（不透明化）
new = '0x%02X%02X%02X' % dark
nblk = re.sub(r'accentContrast:\s*0x[0-9A-Fa-f]{8}', 'accentContrast: %s' % new, blk, count=1)
s = s[:m.start()] + nblk + s[m.end():]
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('feature accentContrast ->', new)
