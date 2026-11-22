from run import *
from PIL import Image,ImageDraw
p=OUT/'images';p.mkdir(exist_ok=True)
im=Image.new('RGBA',(4096,2048));draw=ImageDraw.Draw(im)
for y in range(2048):draw.line((0,y,4095,y),fill=(y%256,(y*3)%256,(y*7)%256,128 if y<1024 else 255))
draw.rectangle((200,200,1800,1000),outline='white',width=12);draw.text((250,250),'C1 ORIGINAL TEST FIXTURE 4096 x 2048',fill='white')
im.save(p/'alpha.png');im.convert('RGB').save(p/'large.jpg',quality=92);im.save(p/'alpha.webp',quality=92)
save('images/SOURCE.json',{'source':'Original deterministic test fixture generated in this C1 run; no user image','license':'CC0-1.0','notPhotograph':True,'files':[{'path':x.name,'sha256':digest(x),'bytes':x.stat().st_size} for x in p.iterdir() if x.is_file()]})
