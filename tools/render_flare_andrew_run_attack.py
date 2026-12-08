"""Bake independent running legs and upper-body attack poses into sprite cells.

Run with Blender 4.2 Python after fetching FLARE model sources, e.g.
  python3 tools/render_flare_andrew_run_attack.py --profile mixed
  python3 tools/render_flare_andrew_run_attack.py --profile mixed --sample

Each action contains 4 upper-body phases x 8 running phases x 8 directions.
The original source rig has Back as the parent of Hip. We take Back and arms
from the selected action and Hip and descendants from the run cycle. These are
pre-rendered combinations, not a runtime skeletal animation system. Output is
in .cache and must be packed with package_flare_andrew_run_attack.py.
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--profile', choices=('mace', 'pistols', 'mixed', 'sword', 'rapier', 'swordshield'), required=True)
parser.add_argument('--sample', action='store_true')
parser.add_argument('--resume', action='store_true', help='reuse already rendered cells from the same source revision')
args = parser.parse_args()

scripts = {'mace': 'render_flare_andrew_v2.py', 'pistols': 'render_flare_andrew_dual.py', 'mixed': 'render_flare_andrew_mixed.py', 'sword': 'render_flare_andrew_sword.py', 'rapier': 'render_flare_andrew_rapier.py', 'swordshield': 'render_flare_andrew_swordshield.py'}
actions = {'mace': {'main': [13, 14, 15, 16]},
           'pistols': {'main': [33, 34, 35, 36]},
           'mixed': {'main': [13, 14, 15, 16], 'offhand': [33, 34, 35, 36]},
           'sword': {'main': [13, 14, 15, 16]},
           'rapier': {'main': [13, 14, 15, 16]},
           'swordshield': {'main': [13, 14, 15, 16]}}
# Reuse the actual rig, materials, equipment and source animation used for
# each existing atlas. Execute setup only, not its full rendering loop.
script = ROOT / 'tools' / scripts[args.profile]
source = script.read_text()
marker = '\nfor direction in range(8):'
assert source.count(marker) == 1
namespace = {'__file__': str(script), '__name__': '__run_attack_setup__'}
exec(compile(source.split(marker)[0], str(script), 'exec'), namespace)
scene = namespace['scene']
arm = namespace['arm']
platform = namespace['platform']
base_rotation = namespace['base_rotation']
bpy = namespace['bpy']
math = namespace['math']

# Take exact evaluated poses *before* adding any new animation keys; otherwise
# key interpolation could modify the original running or attack cycles.
def capture(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    return {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy()) for pb in arm.pose.bones}

run_poses = [capture(frame) for frame in range(5, 13)]
action_poses = {name: [capture(frame) for frame in frames] for name, frames in actions[args.profile].items()}
lower = {b.name for b in arm.data.bones if b.name == 'Hip' or 'Hip' in {p.name for p in b.parent_recursive}}
assert {'Hip', 'Thigh.Left', 'Shin.Right', 'Foot.Left'} <= lower
assert 'Back' not in lower and 'Upperarm.Left' not in lower
print('LOWER BONES', sorted(lower), flush=True)

# New frames in isolated animation range; exact integer frames are rendered.
new_frames = {}
for action_index, (action, poses) in enumerate(action_poses.items()):
    for upper in range(4):
        for run in range(8):
            target = 100 + action_index*32 + upper*8 + run
            for pb in arm.pose.bones:
                loc, quat, scale = (run_poses[run] if pb.name in lower else poses[upper])[pb.name]
                pb.location, pb.rotation_quaternion, pb.scale = loc, quat, scale
                for path in ('location', 'rotation_quaternion', 'scale'):
                    pb.keyframe_insert(data_path=path, frame=target, group=pb.name)
            new_frames[(action, upper, run)] = target

out = ROOT / '.cache/flare-render-runattack' / args.profile
out.mkdir(parents=True, exist_ok=True)
directions = (0, 2, 4, 6) if args.sample else range(8)
upper_frames = (0, 1, 2, 3)
run_frames = (0, 3) if args.sample else range(8)
for direction in directions:
    platform.rotation_euler.z = base_rotation - math.radians(45 * (direction + 1))
    bpy.context.view_layer.update()
    for action in actions[args.profile]:
        for upper in upper_frames:
            for run in run_frames:
                target = out / f'{action}-d{direction}-u{upper}-r{run}.png'
                if args.resume and target.exists():
                    continue
                scene.frame_set(new_frames[(action, upper, run)])
                bpy.context.view_layer.update()
                scene.render.filepath = str(target)
                bpy.ops.render.render(write_still=True)
                print('RENDERED', args.profile, action, direction, upper, run, flush=True)
