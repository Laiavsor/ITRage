#!/usr/bin/env python3
"""Compose original FLARE layers into a reproducible animation study (Pillow).

NOT a finished Andrew sprite. A palette pass is deliberately distinct from a
redraw. Coordinates, frame order and layer order follow FLARE source files.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'assets/third-party/flare'
OUT = ROOT / 'assets/sprite-study/flare-pilot'
OUT.mkdir(parents=True, exist_ok=True)
DIRECTIONS = ('SW', 'W', 'NW', 'N', 'NE', 'E', 'SE', 'S')
# OFF is absent by design. Foreground order is direction-dependent.
ORDERS = [
    ('mace', 'plate_boots', 'plate_greaves', 'plate_gauntlets', 'plate_cuirass', 'male_head1'),
    ('mace', 'plate_boots', 'plate_greaves', 'plate_gauntlets', 'plate_cuirass', 'male_head1'),
    ('mace', 'plate_boots', 'plate_greaves', 'plate_gauntlets', 'plate_cuirass', 'male_head1'),
    ('plate_boots', 'plate_greaves', 'plate_gauntlets', 'plate_cuirass', 'male_head1', 'mace'),
    ('plate_boots', 'plate_greaves', 'plate_gauntlets', 'plate_cuirass', 'male_head1', 'mace'),
    ('plate_boots', 'plate_greaves', 'plate_gauntlets', 'plate_cuirass', 'male_head1', 'mace'),
    ('plate_boots', 'plate_greaves', 'plate_gauntlets', 'mace', 'plate_cuirass', 'male_head1'),
    ('mace', 'plate_boots', 'plate_greaves', 'plate_gauntlets', 'plate_cuirass', 'male_head1'),
]
NAMES = set(sum((list(order) for order in ORDERS), []))

def tint(im, name):
    # An explicitly exploratory palette-only treatment, not a hand redraw.
    if name == 'male_head1':
        return im
    r, g, b, a = im.split()
    if name == 'mace':
        r = r.point(lambda x: min(255, round(x * 1.18)))
        g = g.point(lambda x: min(255, round(x * 1.02)))
        b = b.point(lambda x: min(255, round(x * .78)))
    else:
        r = r.point(lambda x: min(255, round(x * 1.08)))
        g = g.point(lambda x: min(255, round(x * 1.00)))
        b = b.point(lambda x: min(255, round(x * .88)))
    return Image.merge('RGBA', (r, g, b, a))

def build():
    layers = {name: Image.open(SRC / (name + '.png')).convert('RGBA') for name in NAMES}
    for name, image in layers.items():
        assert image.height == 1024 and image.width >= 16 * 128, (name, image.size)
    atlas = Image.new('RGBA', (16 * 128, 8 * 128))
    for direction in range(8):
        for frame in range(16):
            cell = Image.new('RGBA', (128, 128))
            for name in ORDERS[direction]:
                layer = layers[name].crop((128 * frame, 128 * direction, 128 * (frame + 1), 128 * (direction + 1)))
                cell.alpha_composite(tint(layer, name))
            atlas.alpha_composite(cell, (128 * frame, 128 * direction))
    atlas.save(OUT / 'flare-palette-study.png', optimize=True)
    # A source-compatible looping preview: animation frames are not invented.
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
    bold = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 19)
    frames = []
    for step in range(24):
        # 0..7 walk, 8..15 idle, 16..23 attack: source has only 4 swing frames.
        if step < 8:
            idx, title = 4 + step, 'RUN · 8 source frames'
        elif step < 16:
            idx, title = [0,1,2,3,2,1,0,0][step - 8], 'STANCE · 4 source frames'
        else:
            idx, title = [0,12,12,13,13,14,15,0][step - 16], 'SWING · 4 source frames'
        sheet = Image.new('RGB', (1024, 260), '#272421')
        draw = ImageDraw.Draw(sheet)
        draw.text((20, 10), 'FLARE BASE + PALETTE STUDY — NOT FINAL ANDREW', font=bold, fill='#e3d1ae')
        draw.text((20, 38), title, font=font, fill='#bfae93')
        for d, name in enumerate(DIRECTIONS):
            x = d * 128
            cell = atlas.crop((idx*128, d*128, (idx+1)*128, (d+1)*128))
            # 2x nearest preserves original pixels; crop into a 128px-wide viewport.
            zoom = cell.resize((256,256), Image.Resampling.NEAREST)
            sheet.paste(zoom, (x-64, 0), zoom)
            draw.text((x+64, 235), name, anchor='mm', font=font, fill='#e3d1ae')
        frames.append(sheet)
    frames[0].save(OUT / 'flare-animation-study.gif', save_all=True, append_images=frames[1:], duration=100, loop=0, disposal=2, optimize=False)
    # Still contact sheet lets users inspect all directions and sequential poses.
    sheet = Image.new('RGB', (8*128, 4*128+34), '#272421')
    draw = ImageDraw.Draw(sheet)
    for d, name in enumerate(DIRECTIONS):
        draw.text((d*128+64, 16), name, anchor='mm', font=font, fill='#e3d1ae')
        for step in range(4):
            cell = atlas.crop(((12+step)*128, d*128, (13+step)*128, (d+1)*128))
            zoom = cell.resize((218,218), Image.Resampling.NEAREST)
            viewport = zoom.crop((45, 48, 173, 176))
            sheet.paste(viewport, (d*128, 34+step*128), viewport)
    sheet.save(OUT / 'flare-swing-study.png')
    print('Built 8 x 16 synchronized source frames (stance/run/swing).')

if __name__ == '__main__':
    build()
