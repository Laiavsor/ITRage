#!/usr/bin/env python3
"""Pack the body-only color/depth sheets and shared sword socket data."""
from pathlib import Path
import json
import os
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
PROFILE=os.environ.get('ANDREW_PROFILE','slashing')
if PROFILE not in ('slashing','piercing','swordshield','blunt','ranged','casting','piercingshield','bluntshield','rangedshield','castingshield','pairranged','pairblunt','pairpiercing','paircasting','pairslashing'): raise ValueError(f'Unknown profile: {PROFILE}')
SOURCE=ROOT/('.cache/andrew-modular-render'+('-'+PROFILE if PROFILE!='slashing' else ''))
OUT=ROOT/('assets/sprite-study/andrew-modular'+('-'+PROFILE if PROFILE!='slashing' else ''))
CELL=192


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    metadata=json.loads((SOURCE/'sockets.json').read_text())
    for mode,frames,rows in (('base',16,8),('run',32,16)):
        for kind in ('body','depth'):
            sheet=Image.new('RGBA',(CELL*16,CELL*rows))
            for direction in range(8):
                for frame in range(frames):
                    col=frame if mode=='base' else frame%16
                    row=direction if mode=='base' else direction*2+frame//16
                    path=SOURCE/f'{mode}-d{direction}-f{frame:02}-{kind}.png'
                    with Image.open(path) as image:
                        cell=image.convert('RGBA')
                    if cell.size!=(CELL,CELL): raise ValueError(f'Invalid cell: {path}')
                    # For depth, preserve RG channel values instead of blending.
                    sheet.paste(cell,(col*CELL,row*CELL))
            sheet.save(OUT/f'andrew-{mode}-{kind}.png',optimize=True)
    (OUT/'sockets.json').write_text(json.dumps(metadata,separators=(',',':')))
    print('Packed shared Andrew body, depth and 384 socket poses')

if __name__=='__main__': main()
