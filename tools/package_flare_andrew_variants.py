#!/usr/bin/env python3
"""Pack 8-direction FLARE-derived rapier and sword/shield studies."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/sprite-study/flare-sword'
VARIANTS={'rapier':'andrew-onehand-rapier.png','swordshield':'andrew-sword-shield.png'}
CELL=192


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--variant', choices=tuple(VARIANTS), help='pack only one variant')
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    for variant,filename in VARIANTS.items():
        if args.variant and args.variant!=variant:
            continue
        atlas=Image.new('RGBA',(16*CELL,8*CELL))
        for direction in range(8):
            for frame in range(16):
                path=ROOT/f'.cache/flare-render-{variant}/d{direction}-f{frame:02}.png'
                with Image.open(path) as source:
                    image=source.convert('RGBA')
                if image.size!=(CELL,CELL):
                    raise ValueError(f'Invalid cell {path}: {image.size}')
                atlas.alpha_composite(image,(frame*CELL,direction*CELL))
        atlas.save(OUT/filename,optimize=True)
        if variant=='rapier':
            # Show each direction through a short stance/thrust/recovery cycle.
            steps=[0,0,12,13,14,15,0,0]
            frames=[]
            for frame in steps:
                preview=Image.new('RGB',(CELL*8,222),'#292723')
                draw=ImageDraw.Draw(preview)
                for direction,label in enumerate(('S','SE','E','NE','N','NW','W','SW')):
                    cell=atlas.crop((frame*CELL,direction*CELL,(frame+1)*CELL,(direction+1)*CELL))
                    preview.paste(cell,(direction*CELL,8),cell)
                    draw.text((direction*CELL+90,205),label,fill='#dfccb3')
                frames.append(preview)
            frames[0].save(OUT/'andrew-rapier-thrust.gif',save_all=True,append_images=frames[1:],duration=120,loop=0,disposal=2,optimize=False)
        print('Packed',variant,'8 directions x 16 cells')

if __name__=='__main__':
    main()
