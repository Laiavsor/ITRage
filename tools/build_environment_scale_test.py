"""Compare 80% environment scale with unchanged 96px character sprites.

Pillow required. Scene is illustrative, not game render; reflected borders
extend the source image solely to test scale, and are not reusable map art.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/sprite-study'
src = Image.open(OUT/'scene-empty.png').convert('RGB')
w,h=src.size
# The existing frame sees the whole 1024px source width. To zoom the same
# background out to 80%, extend its left and right edges to 1280px, then use
# the center 4:3 rectangle. Reflections are only a temporary edge filler.
extra=round(w*0.125)
wide=Image.new('RGB',(w+extra*2,h))
wide.paste(src,(extra,0))
wide.paste(ImageOps.mirror(src.crop((0,0,extra,h))),(0,0))
wide.paste(ImageOps.mirror(src.crop((w-extra,0,w,h))),(extra+w,0))
crop_h=round(wide.width*3/4)
top=(h-crop_h)//2
bg=wide.crop((0,top,wide.width,top+crop_h)).resize((800,600),Image.Resampling.LANCZOS)
d=ImageDraw.Draw(bg)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
for x,label in [(305,'east'),(495,'south')]:
    sprite=Image.open(OUT/f'andrew-{label}-96.png').convert('RGBA')
    ground=338
    d.ellipse((x-23,ground-6,x+23,ground+6),fill=(23,20,17))
    bg.paste(sprite,(x-80,ground-140),sprite)
    d.text((x,ground+18),label.upper(),anchor='mt',font=font,fill=(240,222,186),stroke_width=2,stroke_fill=(32,28,25))
bg.save(ROOT/'docs/andrew-environment-scale-80.png')
print(f'background {src.size} extended to {wide.size}; resulting 800x600; environment scale exactly 80%, characters untouched')
