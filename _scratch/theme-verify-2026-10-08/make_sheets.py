"""A11 复核拼图：22 套主题截图的主题签名板裁剪图 + 全页缩略拼图。"""
from PIL import Image
import os

D = r"F:\workspace\pi-mobile\_scratch\theme-verify-2026-10-08"
NAMES = [
    ("01", "bento"), ("02", "swiss"), ("03", "glass"), ("04", "neubrutalism"),
    ("05", "exaggerated"), ("06", "flat"), ("07", "dimensional"), ("08", "softui"),
    ("09", "oled"), ("10", "hero"), ("11", "feature"), ("12", "story"),
    ("13", "executive"), ("14", "dense"), ("15", "organic"), ("16", "memphis"),
    ("17", "vaporwave"), ("18", "aurora"), ("19", "brutalism"), ("20", "skeuomorphic"),
    ("21", "pipoc"), ("22", "pipog"),
]
FILES = [f"a11_{n}_{i}.png" for n, i in NAMES]
CROP = (2470, 1490, 3185, 2050)


def board_sheet(sub, out):
    ims = [Image.open(os.path.join(D, f)).crop(CROP) for f in sub]
    w, h = ims[0].size
    cols = 2
    rows = (len(ims) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * w, rows * h), (15, 15, 15))
    for k, im in enumerate(ims):
        canvas.paste(im, ((k % cols) * w, (k // cols) * h))
    canvas.save(os.path.join(D, out))
    print(out, canvas.size)


board_sheet(FILES[0:8], "review_board_1.png")
board_sheet(FILES[8:16], "review_board_2.png")
board_sheet(FILES[16:22], "review_board_3.png")

thumb_w = 640
ims = []
for f in FILES:
    im = Image.open(os.path.join(D, f))
    ims.append(im.resize((thumb_w, int(im.height * thumb_w / im.width))))
cols = 4
rows = (len(ims) + cols - 1) // cols
w, h = ims[0].size
canvas = Image.new("RGB", (cols * w, rows * h), (15, 15, 15))
for k, im in enumerate(ims):
    canvas.paste(im, ((k % cols) * w, (k // cols) * h))
canvas.save(os.path.join(D, "review_contact_full.png"))
print("review_contact_full.png", canvas.size)
