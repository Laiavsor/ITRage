"""Create one temporary 72px-tall Andrew sprite and a 1:1 scene preview.

Requires Pillow: python3 -m pip install Pillow (prefer a virtual environment).
The sprite is downsampled from an AI concept, not painted or animated frames.
The scene is concept artwork, not an in-game screenshot or a tileable map.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/sprite-study'
OUT.mkdir(parents=True, exist_ok=True)
source = Image.open(ROOT / 'assets/andrew-sprite-stance-v3.png').convert('RGBA')
width, height = source.size
pixels = source.load()
for y in range(height):
    for x in range(width):
        r,g,b,a = pixels[x,y]
        # The concept background is magenta. Remove isolated gaps too.
        if r > 85 and b > 65 and r > g * 1.38 and b > g * 1.25:
            pixels[x,y] = (0,0,0,0)
# Body extends approximately from y=40 to the foot at y=995 in this concept.
# These coordinates and the point between the feet are manual estimates.
scale = 72 / 955
small = source.resize((round(width*scale), round(height*scale)), Image.Resampling.LANCZOS)
frame = Image.new('RGBA', (128,128))
anchor_src = (550, 995)
pivot = (64, 112)
frame.alpha_composite(small,(round(pivot[0]-anchor_src[0]*scale),round(pivot[1]-anchor_src[1]*scale)))
frame.save(OUT/'andrew-east-72.png')
# Crop environment, then render a single sprite at its native size.
back=Image.open(OUT/'scene-empty.png').convert('RGB')
w,h=back.size
crop_h=round(w*3/4)
top=(h-crop_h)//2
back=back.crop((0,top,w,top+crop_h)).resize((800,600),Image.Resampling.LANCZOS)
px,py=420,338
ImageDraw.Draw(back).ellipse((px-19,py-5,px+19,py+5), fill=(23,20,17))
back.paste(frame,(px-pivot[0],py-pivot[1]),frame)
back.save(ROOT/'docs/andrew-east-72-scene.png')
print('frame 128x128, body approximately 72 px, pivot 64,112; scene 800x600')
