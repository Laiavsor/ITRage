#!/usr/bin/env python3
"""Pack body, depth and two sockets for independently animated mixed hands."""
from pathlib import Path
import json
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'.cache/andrew-modular-render-mixed'
OUT=ROOT/'assets/sprite-study/andrew-modular-mixed'
CELL=192

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    metadata=json.loads((SRC/'sockets.json').read_text())
    for mode,frames,cols,rows in [('base',20,20,8),('run',32,16,16),('offrun',32,16,16)]:
        for kind in ('body','depth'):
            sheet=Image.new('RGBA',(cols*CELL,rows*CELL))
            for d in range(8):
                for f in range(frames):
                    col=f if mode=='base' else f%16;row=d if mode=='base' else d*2+f//16
                    path=SRC/f'{mode}-d{d}-f{f:02}-{kind}.png'
                    with Image.open(path) as img:
                        if img.size!=(CELL,CELL):raise ValueError(path)
                        sheet.paste(img.convert('RGBA'),(col*CELL,row*CELL))
            sheet.save(OUT/f'andrew-{mode}-{kind}.png',optimize=True)
    (OUT/'sockets.json').write_text(json.dumps(metadata,separators=(',',':')))
    print('Packed mixed body, depth, two sockets and independent actions')
if __name__=='__main__':main()
