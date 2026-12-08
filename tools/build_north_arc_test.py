"""Temporary three-view turn study, not a game screenshot or finished animation."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from build_sprite_scale_test import frame
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'assets/sprite-study'
# Hand-measured head/feet and between-feet anchors, intended for rough comparison.
for name,height,anchor in [('ne',914,(525,990)),('nw',921,(545,985))]:
    frame(OUT/f'andrew-{name}-source.png',height,anchor).save(OUT/f'andrew-{name}-96.png')
src=Image.open(OUT/'scene-empty.png').convert('RGB');w,h=src.size; extra=round(w*.125)
wide=Image.new('RGB',(w+2*extra,h));wide.paste(src,(extra,0));wide.paste(ImageOps.mirror(src.crop((0,0,extra,h))),(0,0));wide.paste(ImageOps.mirror(src.crop((w-extra,0,w,h))),(w+extra,0))
ch=round(wide.width*3/4); top=(h-ch)//2
im=wide.crop((0,top,wide.width,top+ch)).resize((800,600),Image.Resampling.LANCZOS)
d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
for x,name in [(240,'nw'),(400,'north'),(560,'ne')]:
    spr=Image.open(OUT/f'andrew-{name}-96.png').convert('RGBA');y=338
    d.ellipse((x-23,y-6,x+23,y+6),fill=(23,20,17));im.paste(spr,(x-80,y-140),spr)
    d.text((x,y+18),name.upper(),anchor='mt',font=font,fill=(240,222,186),stroke_width=2,stroke_fill=(32,28,25))
im.save(ROOT/'docs/andrew-north-directions-test.png')
