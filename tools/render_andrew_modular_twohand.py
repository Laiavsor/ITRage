"""Render modular body, depth, and socket data for two-handed Andrew profiles."""
from pathlib import Path
import json
import os
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ('twopiercing', 'twoslashing', 'twoblunt', 'tworangedlight', 'tworangedheavy', 'twocasting')
profile = os.environ.get('ANDREW_PROFILE', 'twopiercing')
if profile not in PROFILES:
    raise ValueError(f'Unknown two-hand profile: {profile}')

base_script = ROOT / 'tools/render_flare_andrew_v2.py'
source = base_script.read_text()
marker = '\nfor direction in range(8):'
assert source.count(marker) == 1
ns = {'__file__': str(base_script), '__name__': '__modular_twohand__'}
exec(compile(source.split(marker)[0], str(base_script), 'exec'), ns)

bpy, scene, arm = ns['bpy'], ns['scene'], ns['arm']
platform, base_rotation, math = ns['platform'], ns['base_rotation'], ns['math']
from bpy_extras.object_utils import world_to_camera_view
from andrew_modular_posture import straighten_running_posture, merged_running_action
from andrew_modular_twohand import setup_twohand_profile

bpy.data.objects['Andrew_mace'].hide_render = True
straighten_running_posture(scene, arm, bpy)
setup_twohand_profile(scene, arm, bpy, profile, ns['weighted_mesh'], ns['steel'])

for ob in scene.objects:
    if ob.name.startswith(('Reference ', 'Sword ', 'Rapier ', 'Shield ')):
        ob.hide_render = True


def capture(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    return {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy()) for pb in arm.pose.bones}


run = [capture(f) for f in range(5, 13)]
action = [capture(f) for f in range(13, 17)]
lower = {b.name for b in arm.data.bones if b.name == 'Hip' or 'Hip' in {p.name for p in b.parent_recursive}}
for upper in range(4):
    for stride in range(8):
        target = 100 + upper * 8 + stride
        combined = merged_running_action(run[stride], action[upper], lower)
        for pb in arm.pose.bones:
            loc, quat, scale = combined[pb.name]
            pb.location, pb.rotation_quaternion, pb.scale = loc, quat, scale
            for field in ('location', 'rotation_quaternion', 'scale'):
                pb.keyframe_insert(data_path=field, frame=target, group=pb.name)

scene.render.threads_mode = 'FIXED'
scene.render.threads = int(os.environ.get('ANDREW_THREADS', '2'))
scene.render.use_persistent_data = True
scene.cycles.use_denoising = False
scene.cycles.samples = 24
scene.cycles.max_bounces = 2
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.adaptive_min_samples = 8

scene.view_layers[0].use_pass_z = True
scene.use_nodes = True
scene.render.use_compositing = True
nodes = scene.node_tree.nodes
nodes.clear()
layers = nodes.new('CompositorNodeRLayers')
composite = nodes.new('CompositorNodeComposite')
scene.node_tree.links.new(layers.outputs['Image'], composite.inputs['Image'])
output = nodes.new('CompositorNodeOutputFile')
out = ROOT / f'.cache/andrew-modular-render-{profile}'
out.mkdir(parents=True, exist_ok=True)
output.base_path = str(out)
output.format.file_format = 'OPEN_EXR'
output.format.color_mode = 'RGB'
output.format.color_depth = '32'
scene.node_tree.links.new(layers.outputs['Depth'], output.inputs[0])


def projected(world):
    p = world_to_camera_view(scene, scene.camera, world)
    return [round(p.x * 192, 5), round((1 - p.y) * 192, 5), round(p.z, 6)]


def socket():
    obj = bpy.data.objects['Reference blade'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = obj.to_mesh()
    points = [obj.matrix_world @ mesh.vertices[i].co for i in (0, 1, 2, 3, 8)]
    left = (points[0] + points[3]) * 0.5
    right = (points[1] + points[2]) * 0.5
    origin = (left + right) * 0.5
    result = {
        'origin': projected(origin),
        'tip': projected(points[4]),
        'left': projected(left),
        'right': projected(right),
    }
    obj.to_mesh_clear()
    return result


metadata = {'cell': 192, 'anchor': [96, 159], 'depthScale': 4096, 'base': [[] for _ in range(8)], 'run': [[] for _ in range(8)]}
for direction in range(8):
    platform.rotation_euler.z = base_rotation - math.radians(45 * (direction + 1))
    for mode, frames in [('base', range(1, 17)), ('run', range(100, 132))]:
        for column, frame in enumerate(frames):
            scene.frame_set(frame)
            bpy.context.view_layer.update()
            metadata[mode][direction].append(socket())
            stem = f'{mode}-d{direction}-f{column:02}'
            output.file_slots[0].path = stem + '-z-'
            scene.render.filepath = str(out / (stem + '-body.png'))
            bpy.ops.render.render(write_still=True)
            exr = out / f'{stem}-z-{frame:04}.exr'
            depth = bpy.data.images.load(str(exr), check_existing=False)
            arr = np.empty(192 * 192 * 4, dtype=np.float32)
            depth.pixels.foreach_get(arr)
            z = arr.reshape((192, 192, 4))[::-1, :, 0]
            finite = np.isfinite(z) & (z > 0) & (z < 15.99)
            value = np.zeros((192, 192), dtype=np.uint16)
            value[finite] = np.rint(z[finite] * 4096).astype(np.uint16)
            rgb = np.zeros((192, 192, 4), dtype=np.uint8)
            rgb[:, :, 0] = (value >> 8).astype(np.uint8)
            rgb[:, :, 1] = (value & 255).astype(np.uint8)
            rgb[:, :, 3] = 255
            Image.fromarray(rgb, 'RGBA').save(out / (stem + '-depth.png'))
            bpy.data.images.remove(depth)
            exr.unlink()
        print(f'MODULAR2H {profile} {mode} d{direction}', flush=True)

(out / 'sockets.json').write_text(json.dumps(metadata, separators=(',', ':')))
print(f'RENDERED two-hand {profile}', flush=True)
