#!/usr/bin/env python3
"""Pack body, depth, and socket metadata for a two-handed Andrew profile."""
from pathlib import Path
import json
import os
from PIL import Image
from andrew_modular_pack_util import quantize_body_sheet, quantize_depth_sheet

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ('twopiercing', 'twoslashing', 'twoblunt', 'tworangedlight', 'tworangedheavy', 'twocasting')
PROFILE = os.environ.get('ANDREW_PROFILE', 'twopiercing')
if PROFILE not in PROFILES:
    raise ValueError(f'Unknown two-hand profile: {PROFILE}')

SOURCE = ROOT / f'.cache/andrew-modular-render-{PROFILE}'
OUT = ROOT / f'assets/sprite-study/andrew-modular-{PROFILE}'
CELL = 192


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    metadata = json.loads((SOURCE / 'sockets.json').read_text())
    for mode, frames, rows in (('base', 16, 8), ('run', 32, 16)):
        for kind in ('body', 'depth'):
            sheet = Image.new('RGBA', (CELL * 16, CELL * rows))
            for direction in range(8):
                for frame in range(frames):
                    col = frame if mode == 'base' else frame % 16
                    row = direction if mode == 'base' else direction * 2 + frame // 16
                    path = SOURCE / f'{mode}-d{direction}-f{frame:02}-{kind}.png'
                    with Image.open(path) as image:
                        cell = image.convert('RGBA')
                    if cell.size != (CELL, CELL):
                        raise ValueError(f'Invalid cell: {path}')
                    sheet.paste(cell, (col * CELL, row * CELL))
            out_img = quantize_body_sheet(sheet) if kind == 'body' else quantize_depth_sheet(sheet)
            out_img.save(OUT / f'andrew-{mode}-{kind}.png', optimize=True)
    (OUT / 'sockets.json').write_text(json.dumps(metadata, separators=(',', ':')))
    print(f'Packed two-hand {PROFILE}')


if __name__ == '__main__':
    main()
