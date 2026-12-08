#!/usr/bin/env python3
"""Pack 8-direction FLARE-derived rapier and sword/shield studies."""
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/sprite-study/flare-sword'
VARIANTS={'rapier':'andrew-onehand-rapier.png','swordshield':'andrew-sword-shield.png'}
CELL=192


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    for variant,filename in VARIANTS.items():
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
        print('Packed',variant,'8 directions x 16 cells')

if __name__=='__main__':
    main()
