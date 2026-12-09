#!/usr/bin/env python3
"""Draw replaceable test rapiers, no character pixels or baked animation."""
from pathlib import Path
import json
from PIL import Image, ImageDraw

OUT=Path(__file__).resolve().parents[1]/'assets/sprite-study/andrew-modular-piercing'
OUT.mkdir(parents=True,exist_ok=True)
items=[]
for name,label,colors in [('silver','Учебная рапира',('#cdd4cd','#707f7b','#ae8955','#483b2c')),('tech','Технорапира',('#9ef3d1','#307d70','#6ba69a','#273e36'))]:
    blade,shadow,guard,handle=colors
    im=Image.new('RGBA',(128,256));d=ImageDraw.Draw(im)
    d.polygon([(60,180),(60,69),(64,32),(68,69),(68,180)],fill=blade,outline=shadow)
    d.line((65,40,65,172),fill=shadow,width=2)
    d.rounded_rectangle((60,178,68,217),3,fill=handle,outline=guard,width=2)
    d.arc((46,160,82,195),0,180,fill=guard,width=4)
    d.line((50,179,78,179),fill=guard,width=3)
    d.ellipse((59,214,69,224),fill=guard,outline=handle,width=2)
    filename=f'rapier-{name}.png';im.save(OUT/filename,optimize=True)
    items.append(dict(id=name,name=label,sprite=filename,grip=[64,180],referenceWidth=8,referenceLength=148))
(OUT/'items.json').write_text(json.dumps(dict(category='one-handed-piercing',items=items),ensure_ascii=False,indent=2)+'\n')
