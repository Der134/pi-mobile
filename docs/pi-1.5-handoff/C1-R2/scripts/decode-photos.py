from run import *
from PIL import Image
rows=json.loads((OUT/'photo-pipeline/result.json').read_text());checks=[]
for row in rows:
 p=OUT/'photo-pipeline'/row['output']
 with Image.open(p) as im:
  im.load();actual=Image.MIME[im.format];assert actual==row['result']['mimeType'];assert list(im.size)==[row['result']['width'],row['result']['height']]
  alpha=list(im.getchannel('A').getextrema()) if 'A' in im.getbands() else None;checks.append({'case':row['name'],'format':im.format,'mimeType':actual,'mode':im.mode,'size':list(im.size),'alphaExtrema':alpha,'sha256':digest(p),'bytes':p.stat().st_size})
save('photo-pipeline/independent-decode.json',checks);print(checks)
source=json.loads((OUT/'public-images/SOURCES.json').read_text());source[0]['author']='Hannes Röst';save('public-images/SOURCES.json',source)
