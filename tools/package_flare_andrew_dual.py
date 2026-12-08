#!/usr/bin/env python3
"""Pack the dual-pistol experiment rendered from the FLARE-derived rig."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / '.cache/flare-render-dual'
OUT = ROOT / 'assets/sprite-study/flare-dual'
OUT.mkdir(parents=True, exist_ok=True)
DIRECTIONS = ('S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW')
SIZE = 192

def main():
    atlas = Image.new('RGBA', (SIZE * 16, SIZE * 8))
    cells = []
    for d in range(8):
        row = []
        for f in range(16):
            with Image.open(SRC / f'd{d}-f{f:02}.png') as im:
                cell = im.convert('RGBA')
            if cell.size != (SIZE, SIZE):
                raise ValueError('Unexpected size')
            atlas.alpha_composite(cell, (f*SIZE, d*SIZE))
            row.append(cell)
        cells.append(row)
    atlas.save(OUT / 'andrew-dual-pistols.png', optimize=True)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    steps = [0,1,2,3,2,1,0,1] + list(range(4,12)) + [0,12,13,14,15,0,0,0]
    result = []
    for t, f in enumerate(steps):
        im = Image.new('RGB', (SIZE*8,260), '#292723')
        d = ImageDraw.Draw(im)
        d.text((15,8), 'DUAL PISTOLS STUDY - STANCE / RUN / FIRE (NOT FINAL)', font=font, fill='#dfccb3')
        for i, name in enumerate(DIRECTIONS):
            im.paste(cells[i][f], (i*SIZE,28), cells[i][f])
            d.text((i*SIZE+SIZE//2,245),name,font=font,fill='#dfccb3',anchor='mm')
        result.append(im)
    result[0].save(OUT/'andrew-dual-directions.gif', save_all=True, append_images=result[1:], duration=100, loop=0, disposal=2, optimize=False)
    print('Packed dual-pistol atlas: 8 directions, 16 frames')

if __name__ == '__main__':
    main()
