#!/usr/bin/env python3
"""Two independent placeholder shields for the modular sword/shield rig."""
from pathlib import Path
from PIL import Image, ImageDraw
import json
OUT=Path(__file__).resolve().parents[1]/'assets/sprite-study/andrew-modular-swordshield'
OUT.mkdir(parents=True,exist_ok=True)
items=[]
for name,title,body,rim,mark in [('bronze','Бронзовый щит','#20352d','#b78c53','#d2b47f'),('tech','Технощит','#1a3938','#77a79b','#8bebc3')]:
    im=Image.new('RGBA',(128,192));d=ImageDraw.Draw(im)
    d.polygon([(14,22),(114,22),(114,120),(64,170),(14,120)],fill=rim,outline='#302c23',width=2)
    d.polygon([(21,29),(107,29),(107,116),(64,160),(21,116)],fill=body,outline='#172321',width=2)
    if name=='bronze':
        d.ellipse((46,57,82,93),fill=mark,outline=rim,width=3);d.polygon([(51,91),(77,91),(85,110),(64,139),(43,110)],fill=mark)
    else:
        d.polygon([(64,48),(86,70),(64,92),(42,70)],fill=mark);d.line([(64,92),(64,135)],fill=mark,width=5)
    im.save(OUT/f'shield-{name}.png',optimize=True)
    items.append({'id':name,'name':title,'sprite':f'shield-{name}.png','grip':[64,96],'referenceWidth':100,'referenceLength':74})
(OUT/'shields.json').write_text(json.dumps({'category':'shield','items':items},ensure_ascii=False,indent=2)+'\n')
