"""Build a lightweight experimental sprite atlas from the approved Andrew image.

Requires Pillow only when rebuilding art, not at runtime. These are mesh-warped
poses derived from one drawing, not independently hand-drawn animation frames.
"""
from math import sin, pi
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FRAME_W, FRAME_H = 256, 416
source = Image.open(ROOT / 'assets/sprite-andrew.png').convert('RGBA')
base = Image.new('RGBA', (FRAME_W, FRAME_H))
base.alpha_composite(source, ((FRAME_W - source.width)//2, FRAME_H - source.height - 8))


def pose(mode, phase=0):
    """Smoothly warp a mesh: feet swing in opposition; body shifts on attacks."""
    stride = sin(phase * pi / 2)
    def point(x, y):
        if mode == 'walk':
            # Knees stay anchored; move the left/right feet in opposite directions.
            weight = max(0, min(1, (y - 265) / 110))
            side = max(-1, min(1, (x - 125) / 30))
            shift_x = stride * 12 * weight * side
            shift_y = abs(stride) * 5 * weight * (1 if side > 0 else -1)
            torso = max(0, min(1, (265 - y) / 180)) * stride * 1.8
            return x - shift_x - torso, y + shift_y
        if mode == 'attack':
            # A small wind-up / follow-through lean, anchored at the feet.
            weight = max(0, min(1, (360-y)/220))
            return x - phase * 12 * weight, y + abs(phase) * 2 * weight
        return x, y
    mesh=[]
    step=16
    for y in range(0, FRAME_H, step):
        for x in range(0, FRAME_W, step):
            x2, y2 = min(x+step,FRAME_W), min(y+step,FRAME_H)
            # Pillow QUAD order: upper-left, lower-left, lower-right, upper-right.
            quad = (*point(x,y), *point(x,y2), *point(x2,y2), *point(x2,y))
            mesh.append(((x,y,x2,y2),quad))
    return base.transform((FRAME_W,FRAME_H),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)

# Columns: idle, four walking poses, attack wind-up, attack release.
frames=[base, *(pose('walk',p) for p in (0,1,2,3)), pose('attack',-1),pose('attack',1)]
atlas=Image.new('RGBA',(FRAME_W*len(frames),FRAME_H))
for i,frame in enumerate(frames): atlas.alpha_composite(frame,(i*FRAME_W,0))
atlas.save(ROOT/'assets/andrew-atlas.png',optimize=True)
print('saved',len(frames),'frames',atlas.size)
