#!/usr/bin/env python3
"""Pack Andrew's experimental one-handed sword sprite sheet."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '.cache/flare-render-sword'
OUT = ROOT / 'assets/sprite-study/flare-sword'
CELL = 192


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    atlas=Image.new('RGBA',(16*CELL,8*CELL))
    for direction in range(8):
        for frame in range(16):
            with Image.open(SOURCE/f'd{direction}-f{frame:02}.png') as source:
                image=source.convert('RGBA')
            if image.size != (CELL,CELL):
                raise ValueError(f'Invalid cell {direction}/{frame}: {image.size}')
            atlas.alpha_composite(image,(frame*CELL,direction*CELL))
    atlas.save(OUT/'andrew-onehand-sword.png',optimize=True)
    print('Packed sword: 8 directions x 16 cells')

if __name__ == '__main__':
    main()
