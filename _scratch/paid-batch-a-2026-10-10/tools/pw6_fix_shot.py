import io
import re

P = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\pw5_phone_smoke.py'
s = io.open(P, encoding='utf-8').read()
s = s.replace("img, _ = pi.shot('phone_00_launch')", "img = pi.shot('phone_00_launch')")
s = s.replace("img, _ = pi.shot('phone_01_%s' % label)", "img = pi.shot('phone_01_%s' % label)")
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('patched shot usage =', s.count('img = pi.shot'))
