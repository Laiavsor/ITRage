"""Render body, depth, and dual sockets for asymmetric mixed one-hand pairs."""
from pathlib import Path
import json
import os
import sys
import bpy
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
from andrew_modular_mixpair import (
    ONE_CATEGORIES,
    all_new_mix_pairs,
    extract_category_data,
    setup_mix_scene,
)
from andrew_modular_pack_util import quantize_body_sheet, quantize_depth_sheet
from andrew_modular_posture import merged_running_action

ALL_SLUGS = {slug: (mc, oc) for slug, mc, oc in all_new_mix_pairs()}


def _render_and_package(slug: str, main_cat: str, off_cat: str, cat_cache: dict):
    ns = setup_mix_scene(main_cat, off_cat, cat_cache)
    bpy, scene, arm = ns['bpy'], ns['scene'], ns['arm']
    platform, rotation, math = ns['platform'], ns['base_rotation'], ns['math']
    from bpy_extras.object_utils import world_to_camera_view

    for ob in scene.objects:
        if ob.name == 'Andrew_mace' or ob.name.startswith(('Left ', 'Right ', 'Reference ', 'Sword ', 'Rapier ', 'Shield ')):
            ob.hide_render = True

    def capture(frame):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        return {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy()) for pb in arm.pose.bones}

    run = [capture(f) for f in range(5, 13)]
    main_act = [capture(f) for f in range(13, 17)]
    off_act = [capture(f) for f in range(33, 37)]
    lower = {b.name for b in arm.data.bones if b.name == 'Hip' or 'Hip' in {p.name for p in b.parent_recursive}}
    for action, poses in enumerate((main_act, off_act)):
        for upper in range(4):
            for stride in range(8):
                target = 100 + action * 32 + upper * 8 + stride
                combined = merged_running_action(run[stride], poses[upper], lower)
                for pb in arm.pose.bones:
                    pb.location, pb.rotation_quaternion, pb.scale = combined[pb.name]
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
    tmp = ROOT / f'.cache/andrew-modular-render-{slug}'
    tmp.mkdir(parents=True, exist_ok=True)
    output.base_path = str(tmp)
    output.format.file_format = 'OPEN_EXR'
    output.format.color_mode = 'RGB'
    output.format.color_depth = '32'
    scene.node_tree.links.new(layers.outputs['Depth'], output.inputs[0])

    def project(p):
        a = world_to_camera_view(scene, scene.camera, p)
        return [round(a.x * 192, 5), round((1 - a.y) * 192, 5), round(a.z, 6)]

    def socket(name):
        obj = bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = obj.to_mesh()
        p = [obj.matrix_world @ mesh.vertices[i].co for i in (0, 1, 2, 3, 8)]
        left = (p[0] + p[3]) * 0.5
        right = (p[1] + p[2]) * 0.5
        res = {'origin': project((left + right) * 0.5), 'tip': project(p[4]), 'left': project(left), 'right': project(right)}
        obj.to_mesh_clear()
        return res

    modes = {'base': list(range(1, 17)) + list(range(33, 37)), 'run': range(100, 132), 'offrun': range(132, 164)}
    metadata = {'cell': 192, 'anchor': [96, 159], 'depthScale': 4096, **{m: [[] for _ in range(8)] for m in modes}, 'offhand': {m: [[] for _ in range(8)] for m in modes}}

    out_dir = ROOT / f'assets/sprite-study/andrew-modular-{slug}'
    out_dir.mkdir(parents=True, exist_ok=True)

    for mode, frames in modes.items():
        cols = 20 if mode == 'base' else 16
        rows = 8 if mode == 'base' else 16
        body_sheet = Image.new('RGBA', (cols * 192, rows * 192))
        depth_sheet = Image.new('RGBA', (cols * 192, rows * 192))
        for direction in range(8):
            platform.rotation_euler.z = rotation - math.radians(45 * (direction + 1))
            for col, frame in enumerate(frames):
                scene.frame_set(frame)
                bpy.context.view_layer.update()
                metadata[mode][direction].append(socket('Right reference'))
                metadata['offhand'][mode][direction].append(socket('Left reference'))
                stem = f'{mode}-d{direction}-f{col:02}'
                output.file_slots[0].path = stem + '-z-'
                bpath = tmp / f'{stem}-body.png'
                scene.render.filepath = str(bpath)
                bpy.ops.render.render(write_still=True)
                exr = tmp / f'{stem}-z-{frame:04}.exr'
                depth = bpy.data.images.load(str(exr), check_existing=False)
                arr = np.empty(192 * 192 * 4, dtype=np.float32)
                depth.pixels.foreach_get(arr)
                z = arr.reshape((192, 192, 4))[::-1, :, 0]
                finite = np.isfinite(z) & (z > 0) & (z < 15.99)
                v = np.zeros((192, 192), dtype=np.uint16)
                v[finite] = np.rint(z[finite] * 4096).astype(np.uint16)
                rgb = np.zeros((192, 192, 4), dtype=np.uint8)
                rgb[:, :, 0] = (v >> 8).astype(np.uint8)
                rgb[:, :, 1] = (v & 255).astype(np.uint8)
                rgb[:, :, 3] = 255
                d_cell = Image.fromarray(rgb, 'RGBA')
                bpy.data.images.remove(depth)
                exr.unlink()
                with Image.open(bpath) as im:
                    b_cell = im.convert('RGBA')
                bpath.unlink()
                cx = col if mode == 'base' else col % 16
                ry = direction if mode == 'base' else direction * 2 + col // 16
                body_sheet.paste(b_cell, (cx * 192, ry * 192))
                depth_sheet.paste(d_cell, (cx * 192, ry * 192))
            print(f'MIXPAIR {slug} {mode} d{direction}', flush=True)
        quantize_body_sheet(body_sheet).save(out_dir / f'andrew-{mode}-body.png', optimize=True)
        quantize_depth_sheet(depth_sheet).save(out_dir / f'andrew-{mode}-depth.png', optimize=True)

    (out_dir / 'sockets.json').write_text(json.dumps(metadata, separators=(',', ':')))
    try:
        tmp.rmdir()
    except OSError:
        pass
    print(f'PACKED MIXPAIR {slug}', flush=True)


def main():
    targets = sys.argv[1:] or [os.environ.get('ANDREW_PROFILE', '')]
    targets = [t for t in targets if t]
    if not targets:
        targets = [slug for slug, _, _ in all_new_mix_pairs()]
    for t in targets:
        if t not in ALL_SLUGS:
            raise ValueError(f'Unknown mixpair slug: {t}')
    cat_cache = {cat: extract_category_data(cat) for cat in ONE_CATEGORIES}
    for slug in targets:
        mc, oc = ALL_SLUGS[slug]
        _render_and_package(slug, mc, oc, cat_cache)


if __name__ == '__main__':
    main()
