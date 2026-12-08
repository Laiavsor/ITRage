#!/usr/bin/env python3
"""Pack rendered FLARE derivative and build animation/scene previews. Pillow required."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / '.cache/flare-render-v2'
OUT = ROOT / 'assets/sprite-study/flare-redraw-v2'
OUT.mkdir(parents=True, exist_ok=True)
# Labels are SCREEN-space, not FLARE's world-coordinate direction names.
DIRS = ('S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW')
SIZE = 192
ANCHOR = (96, 159)  # Projected origin is (96, 159.27), rounded for pixel placement.


def main():
    atlas = Image.new('RGBA', (SIZE * 16, SIZE * 8))
    cells = []
    for d in range(8):
        row = []
        for f in range(16):
            im = Image.open(SRC / f'd{d}-f{f:02}.png').convert('RGBA')
            if im.size != (SIZE, SIZE):
                raise ValueError(f'Unexpected cell size: {im.size}')
            atlas.alpha_composite(im, (f * SIZE, d * SIZE))
            row.append(im)
        cells.append(row)
    atlas.save(OUT / 'andrew-flare-redraw-study.png', optimize=True)

    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    titlefont = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
    # Demonstration, not a game timeline: idle, run, then swing in every view.
    sequence = ([0, 1, 2, 3, 2, 1, 0, 1] + list(range(4, 12)) +
                [0, 12, 13, 14, 15, 0, 0, 0])
    gif = []
    for step, f in enumerate(sequence):
        im = Image.new('RGB', (SIZE * 8, 260), '#292723')
        draw = ImageDraw.Draw(im)
        title = 'STANCE' if step < 8 else 'RUN' if step < 16 else 'SWING'
        draw.text((15, 8), 'FLARE-DERIVED STUDY — NOT FINAL ANDREW · ' + title, font=titlefont, fill='#ddcdb2')
        for d in range(8):
            im.paste(cells[d][f], (d * SIZE, 28), cells[d][f])
            draw.text((d * SIZE + SIZE // 2, 245), DIRS[d], font=font, fill='#ddcdb2', anchor='mm')
        gif.append(im)
    gif[0].save(OUT / 'andrew-flare-directions.gif', save_all=True, append_images=gif[1:], duration=100, loop=0, disposal=2, optimize=False)

    # The same illustrative 80%-scale background comparison used previously;
    # reflected edges are a temporary filler, not level art.
    bg = Image.open(ROOT / 'assets/sprite-study/scene-empty.png').convert('RGB')
    w, h = bg.size
    extra = round(w * .125)
    wide = Image.new('RGB', (w + 2 * extra, h))
    wide.paste(bg, (extra, 0))
    wide.paste(ImageOps.mirror(bg.crop((0, 0, extra, h))), (0, 0))
    wide.paste(ImageOps.mirror(bg.crop((w-extra, 0, w, h))), (extra+w, 0))
    crop_h = round(wide.width * 3 / 4)
    top = (h - crop_h) // 2
    bg = wide.crop((0, top, wide.width, top+crop_h)).resize((800, 600), Image.Resampling.LANCZOS)
    bg.save(OUT / 'scene-background.png')
    still = bg.convert('RGBA')
    overlay = Image.new('RGBA', still.size)
    ImageDraw.Draw(overlay).ellipse((378, 345, 422, 355), fill=(15, 14, 13, 184))
    still = Image.alpha_composite(still, overlay)
    still.alpha_composite(cells[2][0], (304, 191))
    still.convert('RGB').save(OUT / 'andrew-scene-still.png')
    scene = []
    for step, f in enumerate(sequence):
        im = bg.copy()
        draw = ImageDraw.Draw(im)
        ground = (400, 350)
        draw.ellipse((ground[0]-22, ground[1]-5, ground[0]+22, ground[1]+5), fill='#181716')
        sprite = cells[2][f]  # screen East
        im.paste(sprite, (ground[0]-ANCHOR[0], ground[1]-ANCHOR[1]), sprite)
        draw.rectangle((0, 0, 800, 38), fill='#252321')
        draw.text((14, 12), 'TEST: FLARE DERIVATIVE  |  EAST  |  NOT FINAL ART', font=font, fill='#eee0c7')
        scene.append(im)
    palette = scene[0].quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in scene]
    indexed[0].save(OUT / 'andrew-flare-scene-test.gif', save_all=True, append_images=indexed[1:], duration=100, loop=0, disposal=1, optimize=True)
    print('Packed 128 source-animation frames and two previews.')


if __name__ == '__main__':
    main()
