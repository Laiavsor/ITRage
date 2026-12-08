#!/usr/bin/env python3
"""Pack Andrew's experimental mace + offhand pistol cells (Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '.cache/flare-render-mixed'
OUT = ROOT / 'assets/sprite-study/flare-mixed'
CELL = 192
DIRECTIONS = ('S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    atlas = Image.new('RGBA', (20*CELL, 8*CELL))
    cells = []
    for d in range(8):
        row = []
        for f in range(20):
            with Image.open(SOURCE / f'd{d}-f{f:02}.png') as source:
                image = source.convert('RGBA')
            if image.size != (CELL, CELL):
                raise ValueError(f'Invalid cell {d}/{f}: {image.size}')
            atlas.alpha_composite(image, (f*CELL, d*CELL))
            row.append(image)
        cells.append(row)
    atlas.save(OUT/'andrew-mace-offhand-pistol.png', optimize=True)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    seq = [0,1,2,3,2,1] + list(range(4,12)) + [0,12,13,14,15,0] + [0,16,17,18,19,0]
    preview=[]
    for i,f in enumerate(seq):
        frame=Image.new('RGB',(CELL*8,260),'#292723')
        draw=ImageDraw.Draw(frame)
        action='STANCE' if i<6 else 'RUN' if i<14 else 'MACE' if i<20 else 'OFFHAND PISTOL'
        draw.text((15,8),'MACE + OFFHAND PISTOL STUDY - '+action+' (NOT FINAL)',font=font,fill='#dfccb3')
        for d,label in enumerate(DIRECTIONS):
            frame.paste(cells[d][f], (d*CELL,28), cells[d][f])
            draw.text((d*CELL+CELL//2,245),label,font=font,fill='#dfccb3',anchor='mm')
        preview.append(frame)
    preview[0].save(OUT/'andrew-mixed-directions.gif',save_all=True,append_images=preview[1:],duration=100,loop=0,disposal=2,optimize=False)
    print('Packed mixed-hand atlas: 8 directions x 20 cells')


if __name__ == '__main__':
    main()
