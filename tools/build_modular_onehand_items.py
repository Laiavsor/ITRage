#!/usr/bin/env python3
"""Placeholder modular weapons: two interchangeable items per profile."""
from pathlib import Path
import json
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]/'assets/sprite-study'
PROFILES={'blunt':('Дробящее','mace'), 'ranged':('Пистолет','pistol'), 'casting':('Фокус','focus')}
for category,(label,prefix) in PROFILES.items():
    root=ROOT/('andrew-modular-'+category);root.mkdir(parents=True,exist_ok=True);items=[]
    for variant in ('plain','tech'):
        im=Image.new('RGBA',(128,256));d=ImageDraw.Draw(im)
        bright,shade,trim=('#b6bcb5','#465a52','#bd9861') if variant=='plain' else ('#8ce7c1','#235c51','#69bea0')
        if category=='blunt':
            d.rounded_rectangle((59,63,69,218),3,fill='#4e3828',outline=trim,width=2)
            d.polygon([(46,38),(52,29),(76,29),(82,38),(82,69),(74,79),(54,79),(46,69)],fill=shade,outline=trim,width=3)
            d.polygon([(52,37),(62,33),(62,71),(52,67)],fill=bright)
            d.ellipse((58,211,70,224),fill=trim,outline=shade,width=2)
        elif category=='ranged':
            d.polygon([(54,179),(56,125),(54,115),(54,36),(74,36),(74,112),(70,125),(70,175)],fill=shade,outline=trim,width=2)
            d.rectangle((57,37,71,105),fill=bright);d.rectangle((54,29,74,39),fill=trim)
            d.polygon([(58,170),(70,170),(73,216),(60,220),(56,211)],fill='#322d24',outline=trim,width=2)
            if variant=='tech':
                for y in (67,80,93):d.line((58,y,70,y),fill='#d9fff0',width=2)
        else:
            d.rounded_rectangle((60,59,68,219),3,fill='#59422d',outline=trim,width=2)
            d.polygon([(64,28),(79,45),(74,64),(64,71),(54,64),(49,45)],fill=shade,outline=trim,width=2)
            d.polygon([(64,34),(73,45),(64,61),(55,45)],fill=bright)
            d.ellipse((58,212,70,224),fill=trim,outline=shade,width=2)
        filename=f'{prefix}-{variant}.png';im.save(root/filename,optimize=True)
        items.append({'id':variant,'name':f'{label} · '+('учебный' if variant=='plain' else 'техно'),'sprite':filename,'grip':[64,180],'referenceWidth':18,'referenceLength':148})
    (root/'items.json').write_text(json.dumps({'category':'one-handed-'+category,'items':items},ensure_ascii=False,indent=2)+'\n')
