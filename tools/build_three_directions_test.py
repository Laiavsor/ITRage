"""Build a three-direction proof image; this is not a sprite sheet or game screenshot.

Requires Pillow. Environment edges are reflected as a temporary scale preview.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from build_sprite_scale_test import frame
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'assets/sprite-study'
north=frame(OUT/'andrew-north-source.png',878,(512,974))
north.save(OUT/'andrew-north-96.png')
src=Image.open(OUT/'scene-empty.png').convert('RGB')
w,h=src.size; extra=round(w*0.125)
wide=Image.new('RGB',(w+2*extra,h));wide.paste(src,(extra,0))
wide.paste(ImageOps.mirror(src.crop((0,0,extra,h))),(0,0))
wide.paste(ImageOps.mirror(src.crop((w-extra,0,w,h))),(w+extra,0))
ch=round(wide.width*3/4);top=(h-ch)//2
bg=wide.crop((0,top,wide.width,top+ch)).resize((800,600),Image.Resampling.LANCZOS)
d=ImageDraw.Draw(bg);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
for x,name in [(240,'east'),(400,'south'),(560,'north')]:
 im=Image.open(OUT/f'andrew-{name}-96.png').convert('RGBA'); y=338
 d.ellipse((x-23,y-6,x+23,y+6),fill=(23,20,17))
 bg.paste(im,(x-80,y-140),im)
 d.text((x,y+18),name.upper(),anchor='mt',font=font,fill=(240,222,186),stroke_width=2,stroke_fill=(32,28,25))
bg.save(ROOT/'docs/andrew-three-direction-test.png')
print('saved 96px North PNG and comparison of three stills')
