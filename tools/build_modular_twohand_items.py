#!/usr/bin/env python3
"""Placeholder modular two-handed weapons: two interchangeable items per profile."""
from pathlib import Path
import json
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / 'assets/sprite-study'

SPECS = {
    'piercing': {
        'dir': 'andrew-modular-twopiercing',
        'category': 'two-handed-piercing',
        'prefix': 'spear',
        'grip': [64, 195],
        'width': 18,
        'length': 170,
        'items': [('plain', 'Копьё · стальное'), ('tech', 'Копьё · энергопика')],
    },
    'slashing': {
        'dir': 'andrew-modular-twoslashing',
        'category': 'two-handed-slashing',
        'prefix': 'greatsword',
        'grip': [64, 180],
        'width': 22,
        'length': 160,
        'items': [('plain', 'Двуручник · стальной'), ('tech', 'Двуручник · из видеокарт')],
    },
    'blunt': {
        'dir': 'andrew-modular-twoblunt',
        'category': 'two-handed-blunt',
        'prefix': 'maul',
        'grip': [64, 140],
        'width': 22,
        'length': 115,
        'items': [('plain', 'Молот · тяжёлый'), ('tech', 'Молот · киберкувалда')],
    },
    'ranged-light': {
        'dir': 'andrew-modular-tworangedlight',
        'category': 'two-handed-ranged-light',
        'prefix': 'carbine',
        'grip': [64, 185],
        'width': 22,
        'length': 150,
        'items': [('plain', 'Карабин · учебный'), ('tech', 'Карабин · техно-помповый')],
    },
    'ranged-heavy': {
        'dir': 'andrew-modular-tworangedheavy',
        'category': 'two-handed-ranged-heavy',
        'prefix': 'heavygun',
        'grip': [64, 192],
        'width': 28,
        'length': 165,
        'items': [('plain', 'Пулемёт · тяжёлый'), ('tech', 'SCCM-огнемёт · прототип')],
    },
    'casting': {
        'dir': 'andrew-modular-twocasting',
        'category': 'two-handed-casting',
        'prefix': 'staff',
        'grip': [64, 130],
        'width': 20,
        'length': 105,
        'items': [('plain', 'Посох · учебный'), ('tech', 'Посох · консольный')],
    },
}

for key, spec in SPECS.items():
    out_dir = ROOT / spec['dir']
    out_dir.mkdir(parents=True, exist_ok=True)
    catalog = []
    for variant, label in spec['items']:
        im = Image.new('RGBA', (128, 256))
        d = ImageDraw.Draw(im)
        if variant == 'plain':
            bright, shade, trim, glow = '#c3c8c0', '#48554f', '#bd955c', '#e6c58b'
        else:
            bright, shade, trim, glow = '#8ef0c8', '#204f47', '#67c2a3', '#d9fff2'

        if key == 'piercing':
            # Long shaft with rear butt behind grip and wide spearhead at tip
            d.rectangle((60, 68, 68, 244), fill='#533b2a', outline=trim, width=1)
            d.rectangle((58, 236, 70, 246), fill=trim)
            d.rectangle((57, 64, 71, 74), fill=trim)
            d.polygon([(64, 12), (76, 52), (69, 66), (59, 66), (52, 52)], fill=shade, outline=trim, width=2)
            d.polygon([(64, 16), (71, 50), (64, 62), (57, 50)], fill=bright)
            if variant == 'tech':
                d.line((64, 24, 64, 62), fill=glow, width=2)
                d.rectangle((56, 78, 72, 92), fill='#1b3630', outline=glow, width=1)
        elif key == 'slashing':
            # Long two-handed hilt (below y=180) + crossguard + broad blade
            d.rounded_rectangle((59, 174, 69, 232), 3, fill='#35281f', outline=trim, width=2)
            d.ellipse((55, 226, 73, 242), fill=trim, outline=shade, width=2)
            d.polygon([(38, 163), (90, 163), (86, 176), (42, 176)], fill=trim, outline='#2f251b', width=2)
            d.polygon([(52, 163), (76, 163), (73, 38), (64, 16), (55, 38)], fill=shade, outline=trim, width=2)
            d.polygon([(56, 161), (64, 161), (64, 22), (58, 40)], fill=bright)
            if variant == 'tech':
                # Graphics-card heatpipe / fin motif
                for y in range(58, 152, 18):
                    d.rectangle((51, y, 77, y+7), fill='#244b42', outline=glow, width=1)
                d.line((64, 28, 64, 158), fill=glow, width=2)
        elif key == 'blunt':
            # Heavy shaft + massive warhammer head
            d.rounded_rectangle((59, 44, 69, 228), 3, fill='#4f3827', outline=trim, width=2)
            d.ellipse((57, 221, 71, 235), fill=trim, outline=shade, width=2)
            d.polygon([(32, 26), (96, 26), (92, 66), (36, 66)], fill=shade, outline=trim, width=3)
            d.rectangle((37, 32, 62, 60), fill=bright)
            d.polygon([(56, 16), (72, 16), (68, 28), (60, 28)], fill=trim)
            if variant == 'tech':
                for x in (40, 88):
                    d.rectangle((x-3, 30, x+3, 62), fill=glow)
        elif key == 'ranged-light':
            # Stock + receiver + forend + barrel
            d.polygon([(55, 182), (73, 182), (76, 228), (58, 232), (52, 220)], fill='#3a2e25', outline=trim, width=2)
            d.rectangle((51, 108, 77, 186), fill=shade, outline=trim, width=2)
            d.rectangle((54, 70, 74, 114), fill=bright, outline=trim, width=2)
            d.rectangle((58, 26, 70, 72), fill=shade, outline=trim, width=2)
            d.rectangle((56, 22, 72, 31), fill=trim)
            if variant == 'tech':
                for y in (80, 94, 128, 144):
                    d.line((55, y, 73, y), fill=glow, width=2)
        elif key == 'ranged-heavy':
            # Heavy weapon: bulky chassis, drum/tank, dual/triple barrel
            d.polygon([(53, 186), (75, 186), (77, 226), (51, 226)], fill='#2e2a24', outline=trim, width=2)
            d.rounded_rectangle((41, 100, 87, 192), 6, fill=shade, outline=trim, width=2)
            d.ellipse((35, 122, 60, 166), fill='#2c3934', outline=trim, width=2)
            for bx in (52, 64, 76):
                d.rectangle((bx-4, 24, bx+4, 104), fill=bright, outline='#25302c', width=1)
            d.rectangle((46, 22, 82, 33), fill=trim)
            if variant == 'tech':
                # SCCM green/cyan fuel canisters & igniter nozzle
                d.ellipse((36, 125, 58, 162), fill='#1b6a56', outline=glow, width=2)
                d.rectangle((48, 20, 80, 34), fill='#286b58', outline=glow, width=2)
                for y in range(44, 96, 16):
                    d.line((49, y, 79, y), fill=glow, width=2)
        elif key == 'casting':
            # Long two-handed staff with glowing focus cage
            d.rounded_rectangle((60, 62, 68, 236), 3, fill='#563f2c', outline=trim, width=2)
            d.ellipse((57, 228, 71, 242), fill=trim, outline=shade, width=2)
            d.polygon([(64, 14), (84, 38), (76, 66), (52, 66), (44, 38)], fill=shade, outline=trim, width=2)
            d.polygon([(64, 22), (76, 40), (64, 58), (52, 40)], fill=bright)
            d.ellipse((56, 32, 72, 48), fill=glow)
            if variant == 'tech':
                for y in (84, 104, 124):
                    d.line((58, y, 70, y), fill=glow, width=2)

        filename = f"{spec['prefix']}-{variant}.png"
        im.save(out_dir / filename, optimize=True)
        catalog.append({
            'id': variant,
            'name': label,
            'sprite': filename,
            'grip': spec['grip'],
            'referenceWidth': spec['width'],
            'referenceLength': spec['length'],
        })
    (out_dir / 'items.json').write_text(json.dumps({'category': spec['category'], 'items': catalog}, ensure_ascii=False, indent=2) + '\n')
print('Built 12 two-handed placeholder items in 6 categories')
