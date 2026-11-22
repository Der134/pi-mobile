# 自动定位「第 2 行按键带」并生成对照图（避免手工坐标误差）
from PIL import Image

R = Image.open(r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\pipoc_tablet_wide_4pane.png').convert('RGB')
D = Image.open(r'F:\workspace\pi-mobile\_scratch\pixel-2026-10-08\07_row2.png').convert('RGB')
OUT = r'F:\workspace\pi-mobile\_scratch\pixel-2026-10-08\row2_auto.png'


def accent_rows(img, x0, x1, y0, y1, target=(0xD9, 0x77, 0x57), tol=28):
    """统计每行与 accent 接近的像素数，返回 (最佳行中心, 该行计数)。"""
    px = img.load()
    best = (0, -1)
    for y in range(y0, y1):
        n = 0
        for x in range(x0, x1, 2):
            p = px[x, y]
            if abs(p[0] - target[0]) <= tol and abs(p[1] - target[1]) <= tol and abs(p[2] - target[2]) <= tol:
                n += 1
        if n > best[1]:
            best = (y, n)
    return best


ry, rn = accent_rows(R, 352, 985, 30, 110)
dy, dn = accent_rows(D, 880, 2462, 60, 320)
print('render accent row y=%d (n=%d)   device accent row y=%d (n=%d)' % (ry, rn, dy, dn))

rh = 46
dh = int(rh * 2.5)
rcrop = R.crop((352, max(0, ry - rh // 2), 985, max(0, ry - rh // 2) + rh)).resize((1266, 92))
dcrop = D.crop((880, max(0, dy - dh // 2), 2462, max(0, dy - dh // 2) + dh)).resize((1266, 92))
canvas = Image.new('RGB', (1266, 200), (255, 255, 255))
canvas.paste(rcrop, (0, 0))
canvas.paste(dcrop, (0, 104))
canvas.save(OUT)
print('saved', OUT)
