# 官方两套渲染图的用户气泡 / 思考块主色
from collections import Counter
from PIL import Image

R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'


def hist(path, x0, x1, y0, y1, label):
    img = Image.open(path)
    px = img.convert('RGB').load()
    c = Counter()
    for y in range(y0, y1, 2):
        for x in range(x0, x1, 2):
            p = px[x, y]
            if sum(p) > 740:
                continue
            c[(p[0] // 8 * 8, p[1] // 8 * 8, p[2] // 8 * 8)] += 1
    print('==', label)
    for col, n in c.most_common(3):
        print('   #%02X%02X%02X x%d' % (col[0], col[1], col[2], n))


hist(R + r'\pipog_tablet_wide_4pane.png', 352, 985, 200, 280, 'pipog 平板 用户气泡带')
hist(R + r'\pipoc_phone_portrait_chat.png', 0, 360, 150, 230, 'pipoc 手机 用户气泡带')
hist(R + r'\pipog_phone_portrait_chat.png', 0, 360, 150, 230, 'pipog 手机 用户气泡带')
