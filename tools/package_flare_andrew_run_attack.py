#!/usr/bin/env python3
"""Pack run/action combinations into browser-friendly 3072×3072 atlases."""
import argparse
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '.cache/flare-render-runattack'
OUT = ROOT / 'assets/sprite-study/flare-runattack'
CELL = 192
ACTIONS = {'mace': ('main',), 'pistols': ('main',), 'mixed': ('main', 'offhand'), 'sword': ('main',), 'rapier': ('main',), 'swordshield': ('main',)}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--profile', choices=tuple(ACTIONS), help='pack only one profile')
    args=parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for profile, actions in ACTIONS.items():
        if args.profile and args.profile!=profile:
            continue
        for action in actions:
            atlas = Image.new('RGBA', (CELL*16, CELL*16))
            for direction in range(8):
                for upper in range(4):
                    for run in range(8):
                        filename = SOURCE/profile/f'{action}-d{direction}-u{upper}-r{run}.png'
                        with Image.open(filename) as im:
                            cell = im.convert('RGBA')
                        if cell.size != (CELL, CELL):
                            raise ValueError(f'Wrong cell size: {filename}')
                        # Two rows per direction; eight consecutive strides for
                        # each upper-body phase, then another eight.
                        col = (upper % 2)*8 + run
                        row = direction*2 + upper//2
                        atlas.alpha_composite(cell, (col*CELL, row*CELL))
            target = OUT/f'andrew-{profile}-{action}-run.png'
            atlas.save(target, optimize=True)
            print('PACKED', target)


if __name__ == '__main__':
    main()
