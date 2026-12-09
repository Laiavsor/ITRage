"""Compose any asymmetric one-hand weapon pair (main + offhand) on Andrew's rig.

Uses each category's existing right-hand pose/calibration mesh and mirrors the
offhand category's poses and reference geometry cleanly onto the left arm.
"""
from pathlib import Path
import json
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[1]
ONE_CATEGORIES = ('blunt', 'piercing', 'casting', 'ranged', 'slashing')
CALIBRATION_NAME = {
    'blunt': 'Reference blade',
    'ranged': 'Reference blade',
    'casting': 'Reference blade',
    'slashing': 'Sword tapered blade',
    'piercing': 'Rapier blade',
}
ITEM_INFO = {
    'blunt': ('andrew-modular-blunt/mace-tech.png', [64, 180], 18, 148),
    'piercing': ('andrew-modular-piercing/rapier-tech.png', [64, 180], 18, 148),
    'casting': ('andrew-modular-casting/focus-tech.png', [64, 180], 18, 148),
    'ranged': ('andrew-modular-ranged/pistol-tech.png', [64, 180], 18, 148),
    'slashing': ('andrew-modular/sword-tech.png', [64, 180], 18, 148),
}


def mix_slug(main_cat: str, off_cat: str) -> str:
    if main_cat == 'blunt' and off_cat == 'ranged':
        return 'mixed'
    return f'mix-{main_cat}-{off_cat}'


def all_new_mix_pairs():
    out = []
    for main_cat in ONE_CATEGORIES:
        for off_cat in ONE_CATEGORIES:
            if main_cat != off_cat and not (main_cat == 'blunt' and off_cat == 'ranged'):
                out.append((mix_slug(main_cat, off_cat), main_cat, off_cat))
    return out


def _exec_category(cat: str, tag: str):
    if cat in ('blunt', 'ranged', 'casting'):
        import os
        prev = os.environ.get('ANDREW_PROFILE')
        os.environ['ANDREW_PROFILE'] = cat
        try:
            script = ROOT / 'tools/render_andrew_additional_onehand.py'
            ns = {'__file__': str(script), '__name__': f'__mix_{tag}_{cat}__', '__profile_category__': cat}
            exec(compile(script.read_text(), str(script), 'exec'), ns)
            return ns
        finally:
            if prev is None:
                os.environ.pop('ANDREW_PROFILE', None)
            else:
                os.environ['ANDREW_PROFILE'] = prev
    script_map = {
        'slashing': ROOT / 'tools/render_flare_andrew_sword.py',
        'piercing': ROOT / 'tools/render_flare_andrew_rapier.py',
    }
    script = script_map[cat]
    marker = '\nfor direction in range(8):'
    src = script.read_text()
    assert src.count(marker) == 1
    ns = {'__file__': str(script), '__name__': f'__mix_{tag}_{cat}__'}
    exec(compile(src.split(marker)[0], str(script), 'exec'), ns)
    return ns


def extract_category_data(cat: str):
    """Run one-handed category setup and extract poses + calibration mesh geometry."""
    ns = _exec_category(cat, 'extract')
    bpy, scene, arm = ns['bpy'], ns['scene'], ns['arm']
    from andrew_modular_posture import straighten_running_posture
    straighten_running_posture(scene, arm, bpy)

    mirror = Matrix.Diagonal((-1, 1, 1, 1))
    right_names = ('Upperarm.Right', 'Forearm.Right', 'Hand.Right')
    all_bones = [pb.name for pb in arm.pose.bones]

    # Capture raw right-arm armature matrices & full-body local poses for frames 1..16
    poses = {}
    right_mats = {}
    back_mats = {}
    for f in range(1, 17):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        poses[f] = {
            name: (
                arm.pose.bones[name].location.copy(),
                arm.pose.bones[name].rotation_quaternion.copy(),
                arm.pose.bones[name].scale.copy(),
            )
            for name in all_bones
        }
        right_mats[f] = {n: arm.pose.bones[n].matrix.copy() for n in right_names}
        back_mats[f] = arm.pose.bones['Back'].matrix.copy()

    # Rest bone matrices for sagittal mirroring
    rest_lr = {
        base: (
            arm.data.bones[f'{base}.Right'].matrix_local.copy(),
            arm.data.bones[f'{base}.Left'].matrix_local.copy(),
        )
        for base in ('Upperarm', 'Forearm', 'Hand')
    }
    rest_back = arm.data.bones['Back'].matrix_local.copy()

    # Solve mirrored Left-arm quaternions (and mirrored Back/Hip for offhand attack 13..16)
    mirrored_left = {}
    mirrored_back = {}
    mirrored_hip = {}
    for f in range(1, 17):
        if f <= 12:
            scene.frame_set(f)
            bpy.context.view_layer.update()
        else:
            scene.frame_set(1)
            bpy.context.view_layer.update()
            # Mirror Back around Hip for offhand attack so Left-arm matches mirrored torso
            target_back = mirror @ back_mats[f] @ rest_back.inverted() @ mirror @ rest_back
            hip_mat = arm.pose.bones['Hip'].matrix.copy()
            arm.pose.bones['Back'].matrix = target_back
            bpy.context.view_layer.update()
            arm.pose.bones['Hip'].matrix = hip_mat
            bpy.context.view_layer.update()
        mirrored_back[f] = (
            arm.pose.bones['Back'].location.copy(),
            arm.pose.bones['Back'].rotation_quaternion.copy(),
            arm.pose.bones['Back'].scale.copy(),
        )
        mirrored_hip[f] = (
            arm.pose.bones['Hip'].location.copy(),
            arm.pose.bones['Hip'].rotation_quaternion.copy(),
            arm.pose.bones['Hip'].scale.copy(),
        )
        for base in ('Upperarm', 'Forearm', 'Hand'):
            r, l = rest_lr[base]
            target = mirror @ right_mats[f][f'{base}.Right'] @ r.inverted() @ mirror @ l
            arm.pose.bones[f'{base}.Left'].matrix = target
            bpy.context.view_layer.update()
        mirrored_left[f] = {
            f'{base}.Left': (
                arm.pose.bones[f'{base}.Left'].location.copy(),
                arm.pose.bones[f'{base}.Left'].rotation_quaternion.copy(),
                arm.pose.bones[f'{base}.Left'].scale.copy(),
            )
            for base in ('Upperarm', 'Forearm', 'Hand')
        }

    # Extract calibration mesh in Hand.Right local space (at frame 1; all 5 use 9 verts, tip=8)
    scene.frame_set(1)
    bpy.context.view_layer.update()
    cal_name = CALIBRATION_NAME[cat]
    obj = bpy.data.objects[cal_name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = obj.to_mesh()
    pts_world = [obj.matrix_world @ v.co for v in mesh.vertices]
    faces = [tuple(p.vertices) for p in mesh.polygons]
    obj.to_mesh_clear()

    pb_r = arm.pose.bones['Hand.Right']
    body = bpy.data.objects['HumanMale']
    deform_r = arm.matrix_world @ pb_r.matrix @ pb_r.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ body.matrix_world
    inv_r = deform_r.inverted()
    verts_right_local = [tuple(inv_r @ p) for p in pts_world]

    # Mirror calibration mesh for Hand.Left (in frame 1)
    arm_inv = arm.matrix_world.inverted()
    mirrored_world = [arm.matrix_world @ mirror @ arm_inv @ p for p in pts_world]
    pb_l = arm.pose.bones['Hand.Left']
    for bname, (loc, quat, scale) in mirrored_left[1].items():
        pb = arm.pose.bones[bname]
        pb.location, pb.rotation_quaternion, pb.scale = loc, quat, scale
    bpy.context.view_layer.update()
    deform_l = arm.matrix_world @ pb_l.matrix @ pb_l.bone.matrix_local.inverted() @ arm_inv @ body.matrix_world
    inv_l = deform_l.inverted()
    verts_left_local = [tuple(inv_l @ p) for p in mirrored_world]

    return {
        'poses': poses,
        'mirrored_left': mirrored_left,
        'mirrored_back': mirrored_back,
        'mirrored_hip': mirrored_hip,
        'verts_right': verts_right_local,
        'verts_left': verts_left_local,
        'faces': faces,
        'tip_index': 8,
    }


def setup_mix_scene(main_cat: str, off_cat: str, cache_data: dict):
    """Build a fresh base Andrew scene and keyframe main (1..16) + offhand (33..36)."""
    base_script = ROOT / 'tools/render_flare_andrew_v2.py'
    src = base_script.read_text()
    marker = '\nfor direction in range(8):'
    ns = {'__file__': str(base_script), '__name__': f'__mix_scene_{main_cat}_{off_cat}__'}
    exec(compile(src.split(marker)[0], str(base_script), 'exec'), ns)
    bpy, scene, arm = ns['bpy'], ns['scene'], ns['arm']
    from andrew_modular_posture import straighten_running_posture
    straighten_running_posture(scene, arm, bpy)

    main_d = cache_data[main_cat]
    off_d = cache_data[off_cat]

    # Hide built-in mace; create Right reference & Left reference calibration meshes
    bpy.data.objects['Andrew_mace'].hide_render = True
    ns['weighted_mesh']('Right reference', main_d['verts_right'], main_d['faces'], [ns['steel']], [0] * len(main_d['faces']), 'Hand.Right')
    ns['weighted_mesh']('Left reference', off_d['verts_left'], off_d['faces'], [ns['steel']], [0] * len(off_d['faces']), 'Hand.Left')

    right_arm_bones = ('Upperarm.Right', 'Forearm.Right', 'Hand.Right')
    left_arm_bones = ('Upperarm.Left', 'Forearm.Left', 'Hand.Left')
    all_bones = [pb.name for pb in arm.pose.bones]

    # Clear existing keyframes above 17 if any, and write frames 1..16 + 33..36
    # Frames 1..12: base stance/run torso+legs + main right arm (1..12) + mirrored off left arm (1..12)
    # Frames 13..16: main_cat full pose (torso/legs/right arm) + off_cat mirrored left arm in frame 1 stance
    # Frames 33..36: off_cat mirrored torso (around grounded frame-1 Hip/legs) + main_cat right arm in frame 1 stance + off_cat mirrored left arm (13..16)
    def write_frame(target_f, pose_dict):
        for name, (loc, quat, scale) in pose_dict.items():
            pb = arm.pose.bones[name]
            pb.location, pb.rotation_quaternion, pb.scale = loc, quat, scale
            for path in ('location', 'rotation_quaternion', 'scale'):
                pb.keyframe_insert(data_path=path, frame=target_f, group=name)

    for f in range(1, 13):
        composed = dict(main_d['poses'][f])
        for lb in left_arm_bones:
            composed[lb] = off_d['mirrored_left'][f][lb]
        write_frame(f, composed)

    for f in range(13, 17):
        composed = dict(main_d['poses'][f])
        for lb in left_arm_bones:
            composed[lb] = off_d['mirrored_left'][1][lb]
        write_frame(f, composed)

    # Boundary frame 32/37 isn't needed if 33..36 are only evaluated at integer frames
    for idx, src_f in enumerate(range(13, 17)):
        target_f = 33 + idx
        composed = dict(main_d['poses'][1])  # grounded frame-1 legs + head
        composed['Back'] = off_d['mirrored_back'][src_f]
        composed['Hip'] = off_d['mirrored_hip'][src_f]
        for rb in right_arm_bones:
            composed[rb] = main_d['poses'][1][rb]
        for lb in left_arm_bones:
            composed[lb] = off_d['mirrored_left'][src_f][lb]
        write_frame(target_f, composed)

    ns['main_tip_index'] = main_d['tip_index']
    ns['off_tip_index'] = off_d['tip_index']
    return ns
