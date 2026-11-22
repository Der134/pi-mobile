from run import *
import urllib.request
from PIL import Image
items=[{'name':'Fronalpstock_big.jpg','url':'https://upload.wikimedia.org/wikipedia/commons/3/3f/Fronalpstock_big.jpg','page':'https://commons.wikimedia.org/wiki/File:Fronalpstock_big.jpg','author':'Hannes Rost','description':'Natural landscape panorama, stitched from 12 photographs','license':'CC BY-SA 3.0','licenseUrl':'https://creativecommons.org/licenses/by-sa/3.0/'},{'name':'PNG_transparency_demonstration_1.png','url':'https://upload.wikimedia.org/wikipedia/commons/4/47/PNG_transparency_demonstration_1.png','page':'https://commons.wikimedia.org/wiki/File:PNG_transparency_demonstration_1.png','author':'Daniel G., Ed g2s, CyberShadow','description':'POV-Ray transparency demonstration, separate alpha fixture; not a natural photograph','license':'CC BY-SA 3.0','licenseUrl':'https://creativecommons.org/licenses/by-sa/3.0/'}]
out=OUT/'public-images';out.mkdir(exist_ok=True)
for item in items:
 request=urllib.request.Request(item['url'],headers={'User-Agent':'PiPocket-C1-R2-conformance/1.0'})
 p=out/item['name'];p.write_bytes(urllib.request.urlopen(request,timeout=90).read());item.update(bytes=p.stat().st_size,sha256=digest(p))
 with Image.open(p) as image:
  image.load();item.update(format=image.format,mode=image.mode,size=list(image.size));item['alphaExtrema']=list(image.getchannel('A').getextrema()) if 'A' in image.getbands() else None
 print(item['name'],item['size'],item['bytes'])
save('public-images/SOURCES.json',items)
(out/'ATTRIBUTION.md').write_text('# CC BY-SA 3.0 test fixtures\n\n'+''.join('**FACT**: '+x['name']+' by '+x['author']+'. Source: '+x['page']+'. License: '+x['licenseUrl']+'. Original files unchanged; output files will be resized/re-encoded by the fixed Pi image pipeline and remain CC BY-SA 3.0.\n\n' for x in items),encoding='utf-8')
