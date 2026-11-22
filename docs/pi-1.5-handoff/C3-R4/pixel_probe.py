import pathlib,hashlib,json,datetime
from PIL import Image
import numpy as np
base=pathlib.Path(__file__).resolve().parent
src=base.parent/'C3-R3/c1-device-fixture-slow/image.png'
screen=base/'final-v2/phone-matrix/success-review-0.png'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
original=Image.open(src).convert('RGBA')
reference=original.resize((2000,1000),Image.Resampling.BILINEAR).resize((1216,608),Image.Resampling.BILINEAR)
shot=Image.open(screen).convert('RGB')
# Crop geometry is inferred from this screenshot; compare only x=900, away from its white border.
# Convert screenshot Display-P3 to sRGB. Reference is read directly in sRGB.
p3_xyz=np.array([[.48657095,.26566769,.19821729],[.22897456,.69173852,.07928691],[0,.04511338,1.04394437]])
xyz_srgb=np.array([[3.2404542,-1.5371385,-.4985314],[-.969266,1.8760108,.041556],[.0556434,-.2040259,1.0572252]])
def converted(v):
 v=np.array(v,dtype=float)/255
 v=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
 v=xyz_srgb@p3_xyz@v
 v=np.clip(v,0,1)
 v=np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055)
 return [int(x) for x in np.rint(v*255)]
background_raw=shot.getpixel((90,600))
background_srgb=converted(background_raw)
rows=[]
for y in [30,100,200,300,400,500,570]:
 a=reference.getpixel((900,y)); b=shot.getpixel((1012,533+y)); alpha=a[3]/255
 composite=[round(a[i]*alpha+background_srgb[i]*(1-alpha)) for i in range(3)]
 rows.append({'reference_xy':[900,y],'screen_xy':[1012,533+y],'reference_srgb_rgba':a,'assumed_composite_srgb':composite,'screen_raw_p3':b,'screen_converted_srgb':converted(b)})
result={'at':datetime.datetime.now().astimezone().isoformat(),'source':str(src),'source_sha256':sha(src),'source_size':list(original.size),'screen':str(screen),'screen_sha256':sha(screen),'screen_size':list(shot.size),'inferred_image_rectangle_xywh':[112,533,1216,608],'reference_resampling_assumption':'bilinear 4096x2048 to 2000x1000 then 1216x608; device filtering and alpha blend color space may differ','background_sample_raw_p3':background_raw,'background_sample_converted_srgb':background_srgb,'samples':rows,'conclusion':'sample values only; do not infer exact pixel equality, defects or performance'}
(base/'pixel-probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(result,ensure_ascii=False,indent=2))
