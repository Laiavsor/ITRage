#!/usr/bin/env python3
"""Make two separate interchangeable flat sword illustrations for the demo.

Coordinates are shared: handle/grip origin (64,180), reference blade width
18 px, and reference point (64,32). The demo projects these through the same
hand socket; neither image includes the character or animation frames.
"""
from pathlib import Path
from PIL import Image, ImageDraw

OUT=Path(__file__).resolve().parents[1]/'assets/sprite-study/andrew-modular'
OUT.mkdir(parents=True,exist_ok=True)


def sword(kind):
    image=Image.new('RGBA',(128,256))
    draw=ImageDraw.Draw(image)
    if kind=='steel':
        draw.polygon([(55,180),(55,60),(64,32),(73,60),(73,180)],fill='#b8c4bf',outline='#4b5b57',width=2)
        draw.polygon([(64,35),(64,177),(71,177),(71,61)],fill='#738984')
        draw.line([(64,43),(64,168)],fill='#e3ebe4',width=2)
        draw.rounded_rectangle((59,176,69,218),3,fill='#59402c',outline='#c79957',width=2)
        draw.polygon([(45,172),(83,172),(86,181),(42,181)],fill='#b48a52',outline='#4f4030')
        draw.ellipse((58,212,70,224),fill='#b48a52',outline='#4f4030',width=2)
    else:
        draw.polygon([(52,180),(52,115),(48,108),(54,99),(54,66),(64,32),(74,66),(74,99),(80,108),(76,115),(76,180)],fill='#2c524c',outline='#a6cabe',width=2)
        draw.polygon([(64,38),(64,176),(73,176),(73,68)],fill='#367e6f')
        for y in (78,98,118,138,158):
            draw.rectangle((56,y,61,y+6),fill='#9cf5c4')
        draw.line([(66,52),(66,167)],fill='#8be7b1',width=3)
        draw.rounded_rectangle((59,176,69,218),3,fill='#24302d',outline='#92ad9c',width=2)
        draw.polygon([(42,170),(86,170),(81,181),(47,181)],fill='#526f5e',outline='#ace0b7')
        draw.ellipse((58,212,70,224),fill='#76d9a3',outline='#233e35',width=2)
    image.save(OUT/f'sword-{kind}.png',optimize=True)


if __name__=='__main__':
    sword('steel');sword('tech')
