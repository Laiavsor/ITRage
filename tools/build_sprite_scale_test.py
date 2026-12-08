"""Build temporary 96-pixel East/South stance comparisons.

Pillow is required. These are reduced concept images, not an animated sheet.
The background is a static illustration, not an in-game environment.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/sprite-study'

def frame(path, body_height, anchor):
    img = Image.open(path).convert('RGBA')
    p = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r,g,b,a = p[x,y]
            if r > 85 and b > 65 and r > g * 1.38 and b > g * 1.25:
                p[x,y] = (0,0,0,0)
    scale = 96 / body_height
    img = img.resize((round(img.width*scale), round(img.height*scale)),Image.Resampling.LANCZOS)
    result = Image.new('RGBA', (160,160))
    pivot = (80,140)
    result.alpha_composite(img,(round(pivot[0]-anchor[0]*scale),round(pivot[1]-anchor[1]*scale)))
    return result

if __name__ == '__main__':
    # Source anchors and body bounds are estimates, not rigorously measured anatomy.
    east = frame(ROOT/'assets/andrew-sprite-stance-v3.png', 955, (550,995))
    south = frame(OUT/'andrew-south-source.png', 805, (520,935))
    for key, im in [('east',east),('south',south)]:
        im.save(OUT/f'andrew-{key}-96.png')
    background = Image.open(OUT/'scene-empty.png').convert('RGB')
    w,h=background.size
    crop_h=round(w*3/4); top=(h-crop_h)//2
    background=background.crop((0,top,w,top+crop_h)).resize((800,600),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(background)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 11)
    for sprite,x,y,label in [(east,305,338,'EAST'),(south,495,338,'SOUTH')]:
        d.ellipse((x-23,y-6,x+23,y+6),fill=(23,20,17))
        background.paste(sprite,(x-80,y-140),sprite)
        d.text((x,y+18),label,anchor='mt',font=font,fill=(240,222,186),stroke_width=2,stroke_fill=(32,28,25))
    background.save(ROOT/'docs/andrew-east-south-96-scene.png')
    print('two 160x160 PNG frames, ~96px body height; fixed 800x600 illustrated background')
