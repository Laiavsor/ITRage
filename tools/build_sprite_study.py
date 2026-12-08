"""Make a static game-scale comparison, not a finished or animated sprite sheet.

Requires Pillow. Source pictures are generated concept art, not layered assets.
"""
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'assets/sprite-study'
OUT.mkdir(parents=True,exist_ok=True)

def remove_bg(path):
    img=Image.open(path).convert('RGBA')
    w,h=img.size
    px=img.load()
    seen=bytearray(w*h)
    q=deque()
    def add(x,y):
        i=y*w+x
        if seen[i]: return
        seen[i]=1
        r,g,b,a=px[x,y]
        # Only border-connected purple/magenta background, not similar interior details.
        if r>85 and b>65 and r>g*1.38 and b>g*1.25:
            px[x,y]=(r,g,b,0)
            q.append((x,y))
    for x in range(w): add(x,0);add(x,h-1)
    for y in range(h): add(0,y);add(w-1,y)
    while q:
        x,y=q.popleft()
        if x: add(x-1,y)
        if x+1<w: add(x+1,y)
        if y: add(x,y-1)
        if y+1<h: add(x,y+1)
    # Remove isolated pockets of the same artificial backdrop (e.g. gaps
    # between an arm and the torso) as well as border-connected background.
    for y in range(h):
        for x in range(w):
            r,g,b,a=px[x,y]
            if a and r>85 and b>65 and r>g*1.38 and b>g*1.25:
                px[x,y]=(r,g,b,0)
    return img

def make_frame(source,body_height,anchor):
    image=remove_bg(source)
    # Anchors estimated from visible feet; requires later hand cleanup.
    factor=70/body_height
    small=image.resize((round(image.width*factor),round(image.height*factor)),Image.Resampling.LANCZOS)
    frame=Image.new('RGBA',(128,128))
    x=round(64-anchor[0]*factor); y=round(112-anchor[1]*factor)
    frame.alpha_composite(small,(x,y))
    return frame

frames={
    'east':make_frame(ROOT/'assets/andrew-sprite-stance-v3.png',960,(550,995)),
    'south':make_frame(OUT/'andrew-south-source.png',805,(520,935)),
}
for name,frame in frames.items():frame.save(OUT/f'andrew-{name}-test.png')

font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(size,bold=False): return ImageFont.truetype(font.replace('Sans.ttf','Sans-Bold.ttf') if bold else font,size)
im=Image.new('RGB',(1120,920),'#101517'); d=ImageDraw.Draw(im)
d.text((30,20),'IT RAGE  /  SPRITE STUDY',font=f(22,True),fill='#e7d3ac')
d.text((30,53),'Static test · 2 directions · 70 px body · not animation',font=f(14),fill='#a6b9ad')
# Abstract 800×400 play area. This is a scale mock-up, not a screenshot from the game.
x0,y0=30,95;d.rectangle((x0,y0,x0+800,y0+400),fill='#272925',outline='#84735a')
for y in range(-16,440,36):
 for x in range(-72,872,72):
    ox=x0+x+((y//36)%2)*36;oy=y0+y
    if not(x0+36<ox<x0+764 and y0+18<oy<y0+382):continue
    d.polygon([(ox,oy-18),(ox+36,oy),(ox,oy+18),(ox-36,oy)],fill='#30312c',outline='#434039')
for cx, name, label in [(x0+260,'east','EAST  →'),(x0+550,'south','SOUTH  ↓')]:
    ground=y0+252
    d.ellipse((cx-20,ground-7,cx+20,ground+7),fill='#101414')
    im.paste(frames[name],(cx-64,ground-112),frames[name])
    d.text((cx-40,ground+27),label,font=f(13,True),fill='#d4c09d')
d.text((x0+14,y0+14),'SCENE SCALE  ·  800 × 400',font=f(12,True),fill='#bbad96')
d.text((x0,y0+415),'Comparison at 1×, not a screenshot from the game.',font=f(13),fill='#a6b9ad')
# Enlargement preserves the same sampled pixels; compare anatomy and equipment.
d.text((30,565),'SAME SPRITES · 2× NEAREST-NEIGHBOR',font=f(13,True),fill='#bbad96')
for cx,name,label in [(185,'east','EAST'),(485,'south','SOUTH')]:
    panel=(cx-128,598,cx+128,880);d.rectangle(panel,fill='#222925',outline='#4b554b')
    zoom=frames[name].resize((256,256),Image.Resampling.NEAREST)
    im.paste(zoom,(cx-128,605),zoom)
    d.text((cx-24,860),label,font=f(12,True),fill='#e3cba7')
d.text((866,108),'STATUS',font=f(14,True),fill='#e0bb77')
for i,line in enumerate(['2 still frames only','South is experimental','Pose differs between','angles; mace is baked','into both images.','No shield.','No walk / attack.']):
 d.text((866,145+i*25),line,font=f(13),fill='#b7c3b7')
im.save(ROOT/'docs/sprite-study-east-south.png')
print('saved frames and static comparison')
