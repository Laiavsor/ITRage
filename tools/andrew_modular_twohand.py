"""Two-handed modular rig poses using SciPy IK for coordinated hand grips.

Solves both arms per keyframe so Hand.Right holds the primary grip and
Hand.Left stays locked onto the weapon's support grip (forend, shaft, or pommel)
across stance, run, standing attack, and running attack frames.
"""
import math
from mathutils import Matrix, Vector, Quaternion
import numpy as np
from scipy.optimize import least_squares


def _basis_matrix(x_axis, y_axis):
    x = x_axis.normalized()
    y = (y_axis - x * y_axis.dot(x)).normalized()
    z = x.cross(y).normalized()
    return Matrix((
        (x.x, y.x, z.x, 0),
        (x.y, y.y, z.y, 0),
        (x.z, y.z, z.z, 0),
        (0,   0,   0,   1),
    ))


def _set_rot(arm, name, base_quat, rx, ry, rz):
    q = base_quat @ Quaternion((1, 0, 0), rx) @ Quaternion((0, 1, 0), ry) @ Quaternion((0, 0, 1), rz)
    arm.pose.bones[name].rotation_quaternion = q


def _solve_arm(scene, arm, side, palm_target, elbow_hint, prev_x=None):
    upper_name = f'Upperarm.{side}'
    fore_name = f'Forearm.{side}'
    hand_name = f'Hand.{side}'
    upper = arm.pose.bones[upper_name]
    fore = arm.pose.bones[fore_name]
    hand = arm.pose.bones[hand_name]
    # Neutral bone-local reference rotations from rest pose
    rest_u = Quaternion((1, 0, 0, 0))
    rest_f = Quaternion((1, 0, 0, 0))
    x0 = np.zeros(5) if prev_x is None else np.array(prev_x, dtype=float)

    def residual(x):
        _set_rot(arm, upper_name, rest_u, x[0], x[1], x[2])
        _set_rot(arm, fore_name, rest_f, x[3], x[4], 0.0)
        bpy_scene_update()
        palm = arm.matrix_world @ hand.head.lerp(hand.tail, 0.48)
        elbow = arm.matrix_world @ fore.head
        err_palm = (palm - palm_target) * 14.0
        err_elbow = (elbow - elbow_hint) * 1.1
        # Encourage natural elbow bend (prefer positive/negative X depending on side? Actually FLARE Forearm bends cleanly)
        reg = x * 0.12
        return np.array([err_palm.x, err_palm.y, err_palm.z,
                         err_elbow.x, err_elbow.y, err_elbow.z,
                         *reg])

    # Small local import hook set by caller
    bpy_scene_update = _solve_arm._update
    def jac(x):
        f0 = residual(x)
        J = np.empty((len(f0), len(x)), dtype=float)
        h = 1e-3
        for j in range(len(x)):
            xp = x.copy(); xp[j] += h
            J[:, j] = (residual(xp) - f0) / h
        return J

    bounds_lo = np.array([-2.6, -2.4, -2.6, -2.6, -1.8])
    bounds_hi = np.array([ 2.6,  2.4,  2.6,  2.6,  1.8])
    x0 = np.clip(x0, bounds_lo + 1e-3, bounds_hi - 1e-3)
    res = least_squares(residual, x0, jac=jac, bounds=(bounds_lo, bounds_hi), max_nfev=90, ftol=1e-4, xtol=1e-4)
    residual(res.x)
    return res.x


def _weapon_specs():
    # Coordinates in rig space (frame 1 upright stance; -Y is forward, -X is right, +Z is up).
    # Each spec defines:
    #   length: calibration blade length from Right origin to tip
    #   support_offset: signed distance along weapon_dir where Hand.Left grips
    #   support_up: extra world-Z offset (e.g., top carry-handle on heavy gun)
    #   stance: (right_palm, weapon_dir, roll_deg, back_yaw_deg)
    #   run_bob: subtle vertical/forward sway amplitude during running
    #   attack: list of 4 (right_palm, weapon_dir, roll_deg, back_yaw_deg, back_pitch_deg)
    return {
        'twopiercing': {
            'length': 0.85,
            'width': 0.045,
            'support_offset': 0.28,
            'support_up': 0.0,
            'stance': (Vector((-0.18, 0.04, 1.00)), Vector((0.18, -0.96, 0.14)).normalized(), 0.0, 10.0),
            'run_sway': (0.015, 0.02),
            'attack': [
                (Vector((-0.20, 0.14, 1.02)), Vector((0.10, -0.99, 0.08)).normalized(), 0.0, 18.0, 0.0),
                (Vector((-0.13, -0.08, 1.05)), Vector((0.06, -0.996, 0.04)).normalized(), 0.0, -4.0, -5.0),
                (Vector((-0.09, -0.18, 1.06)), Vector((0.04, -0.998, 0.02)).normalized(), 0.0, -16.0, -8.0),
                (Vector((-0.16, -0.02, 1.02)), Vector((0.12, -0.985, 0.08)).normalized(), 0.0, 6.0, -2.0),
            ],
        },
        'twoslashing': {
            'length': 0.82,
            'width': 0.060,
            'support_offset': -0.15,
            'support_up': 0.0,
            'stance': (Vector((-0.14, -0.18, 1.08)), Vector((0.36, -0.62, 0.69)).normalized(), -25.0, 10.0),
            'run_sway': (0.015, 0.02),
            'attack': [
                # Windup over right shoulder -> wide diagonal front cleave -> low-left follow-through -> return
                (Vector((-0.26, 0.04, 1.32)), Vector((-0.34, -0.40, 0.85)).normalized(), -25.0, 24.0, 4.0),
                (Vector((-0.14, -0.26, 1.16)), Vector((0.15, -0.95, 0.25)).normalized(), -70.0, -6.0, -6.0),
                (Vector((-0.02, -0.24, 0.96)), Vector((0.72, -0.66, -0.18)).normalized(), -80.0, -22.0, -10.0),
                (Vector((-0.08, -0.22, 1.02)), Vector((0.42, -0.78, 0.45)).normalized(), -40.0, 0.0, -3.0),
            ],
        },
        'twoblunt': {
            'length': 0.62,
            'width': 0.065,
            'support_offset': -0.22,
            'support_up': 0.0,
            'stance': (Vector((-0.14, -0.20, 1.05)), Vector((0.28, -0.68, 0.67)).normalized(), -20.0, 8.0),
            'run_sway': (0.015, 0.02),
            'attack': [
                # High overhead lift -> downward crush -> heavy impact -> recover
                (Vector((-0.10, -0.06, 1.42)), Vector((0.04, -0.48, 0.87)).normalized(), 0.0, 8.0, 8.0),
                (Vector((-0.09, -0.24, 1.22)), Vector((0.08, -0.92, 0.38)).normalized(), -10.0, -6.0, -4.0),
                (Vector((-0.08, -0.24, 0.90)), Vector((0.12, -0.88, -0.46)).normalized(), -15.0, -12.0, -16.0),
                (Vector((-0.11, -0.22, 0.98)), Vector((0.22, -0.82, 0.52)).normalized(), -15.0, 2.0, -4.0),
            ],
        },
        'tworangedlight': {
            'length': 0.58,
            'width': 0.055,
            'support_offset': 0.24,
            'support_up': 0.0,
            'stance': (Vector((-0.15, -0.14, 1.18)), Vector((0.06, -0.998, 0.01)).normalized(), 0.0, 12.0),
            'run_sway': (0.012, 0.015),
            'attack': [
                (Vector((-0.15, -0.14, 1.18)), Vector((0.06, -0.998, 0.01)).normalized(), 0.0, 12.0, 0.0),
                (Vector((-0.16, -0.05, 1.22)), Vector((0.05, -0.955, 0.29)).normalized(), 0.0, 16.0, 8.0),
                (Vector((-0.15, -0.10, 1.20)), Vector((0.06, -0.988, 0.14)).normalized(), 0.0, 14.0, 3.0),
                (Vector((-0.15, -0.14, 1.18)), Vector((0.06, -0.998, 0.01)).normalized(), 0.0, 12.0, 0.0),
            ],
        },
        'tworangedheavy': {
            'length': 0.64,
            'width': 0.075,
            'support_offset': 0.25,
            'support_up': 0.08,
            'stance': (Vector((-0.22, -0.04, 0.90)), Vector((0.04, -0.998, -0.02)).normalized(), 0.0, 8.0),
            'run_sway': (0.012, 0.015),
            'attack': [
                (Vector((-0.22, -0.04, 0.90)), Vector((0.04, -0.998, -0.02)).normalized(), 0.0, 8.0, 0.0),
                (Vector((-0.24, 0.05, 0.93)), Vector((0.03, -0.968, 0.25)).normalized(), 0.0, 13.0, 10.0),
                (Vector((-0.23, 0.00, 0.91)), Vector((0.04, -0.990, 0.12)).normalized(), 0.0, 10.0, 4.0),
                (Vector((-0.22, -0.04, 0.90)), Vector((0.04, -0.998, -0.02)).normalized(), 0.0, 8.0, 0.0),
            ],
        },
        'twocasting': {
            'length': 0.56,
            'width': 0.055,
            'support_offset': -0.22,
            'support_up': 0.0,
            'stance': (Vector((-0.11, -0.28, 1.18)), Vector((0.08, -0.45, 0.89)).normalized(), 0.0, 6.0),
            'run_sway': (0.015, 0.02),
            'attack': [
                # Surge staff forward and lift skyward to channel, then return
                (Vector((-0.12, -0.20, 1.10)), Vector((0.06, -0.32, 0.94)).normalized(), 0.0, 8.0, 2.0),
                (Vector((-0.10, -0.32, 1.32)), Vector((0.04, -0.58, 0.81)).normalized(), 0.0, 2.0, -4.0),
                (Vector((-0.09, -0.34, 1.44)), Vector((0.02, -0.74, 0.67)).normalized(), 0.0, -6.0, -6.0),
                (Vector((-0.10, -0.28, 1.22)), Vector((0.07, -0.50, 0.86)).normalized(), 0.0, 4.0, -1.0),
            ],
        },
    }


def setup_twohand_profile(scene, arm, bpy, profile, weighted_mesh, material):
    specs = _weapon_specs()
    if profile not in specs:
        raise ValueError(f'Unknown two-handed profile: {profile}')
    spec = specs[profile]

    def _update():
        bpy.context.view_layer.update()
    _solve_arm._update = _update

    # Create reference blade attached to Hand.Right in frame 1 rest-aligned pose
    scene.frame_set(1); bpy.context.view_layer.update()
    # Save frame 1 world orientation of Hand.Right for basis mapping
    pb_r = arm.pose.bones['Hand.Right']
    x, y, z = (arm.matrix_world @ pb_r.head).lerp(arm.matrix_world @ pb_r.tail, 0.48)
    body = bpy.data.objects['HumanMale']
    deform = arm.matrix_world @ pb_r.matrix @ pb_r.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ body.matrix_world
    inv = deform.inverted()
    length = spec['length']
    hw = spec['width']
    verts = [
        (x - hw, y, z - 0.016), (x + hw, y, z - 0.016),
        (x + hw, y, z + 0.016), (x - hw, y, z + 0.016),
        (x - hw * 0.7, y - length * 0.85, z - 0.01), (x + hw * 0.7, y - length * 0.85, z - 0.01),
        (x + hw * 0.7, y - length * 0.85, z + 0.01), (x - hw * 0.7, y - length * 0.85, z + 0.01),
        (x, y - length, z),
    ]
    faces = [(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,8,5),(5,8,6),(6,8,7),(7,8,4)]
    weighted_mesh('Reference blade', [tuple(inv @ Vector(v)) for v in verts], faces, [material], [0]*len(faces), 'Hand.Right')
    ref_obj = bpy.data.objects['Reference blade']

    # Calibrate Hand.Right rotation helper: at frame 1 before edits, what is the
    # world basis of Reference blade?
    scene.frame_set(1); bpy.context.view_layer.update()
    eval_ref = ref_obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = eval_ref.to_mesh()
    pts = [eval_ref.matrix_world @ mesh.vertices[i].co for i in (0, 1, 2, 3, 8)]
    eval_ref.to_mesh_clear()
    left0 = (pts[0] + pts[3]) * 0.5
    right0 = (pts[1] + pts[2]) * 0.5
    origin0 = (left0 + right0) * 0.5
    tip0 = pts[4]
    ref_basis0 = _basis_matrix(right0 - left0, origin0 - tip0)
    hand_world0 = (arm.matrix_world @ pb_r.matrix).to_3x3().to_4x4()
    hand_to_ref = hand_world0.inverted() @ ref_basis0

    # Capture original base poses 1..17 before inserting keys
    orig_poses = {}
    for f in range(1, 18):
        scene.frame_set(f); bpy.context.view_layer.update()
        orig_poses[f] = {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy()) for pb in arm.pose.bones}

    arm_bones = ('Upperarm.Right', 'Forearm.Right', 'Hand.Right', 'Upperarm.Left', 'Forearm.Left', 'Hand.Left')
    solved = {}
    prev_r = None
    prev_l = None

    for f in range(1, 17):
        # Start from original frame pose (keeps Back, Hip, legs for stance & run;
        # for attack frames 13..16 start from standing frame 1 legs/torso so Back lean is controlled)
        base_f = 1 if f >= 13 else f
        for name, (loc, quat, scale) in orig_poses[base_f].items():
            pb = arm.pose.bones[name]
            pb.location, pb.rotation_quaternion, pb.scale = loc, quat, scale
        bpy.context.view_layer.update()

        if f <= 4:
            r_palm, w_dir, roll_deg, yaw_deg = spec['stance']
            pitch_deg = 0.0
            bob_z, bob_y = 0.0, 0.0
        elif f <= 12:
            r_palm, w_dir, roll_deg, yaw_deg = spec['stance']
            pitch_deg = 0.0
            phase = (f - 5) / 8.0 * 2.0 * math.pi
            bob_z = spec['run_sway'][0] * math.sin(phase * 2.0)
            bob_y = spec['run_sway'][1] * math.cos(phase)
            yaw_deg = yaw_deg * 0.6 + 5.0 * math.sin(phase)
        else:
            r_palm, w_dir, roll_deg, yaw_deg, pitch_deg = spec['attack'][f - 13]
            bob_z, bob_y = 0.0, 0.0

        # Apply controlled torso yaw/pitch around Hip while keeping Hip fixed
        hip_m = arm.pose.bones['Hip'].matrix.copy()
        pivot = hip_m.translation.copy()
        back = arm.pose.bones['Back']
        if yaw_deg or pitch_deg:
            rot = Matrix.Rotation(math.radians(yaw_deg), 4, 'Z') @ Matrix.Rotation(math.radians(pitch_deg), 4, 'X')
            back.matrix = Matrix.Translation(pivot) @ rot @ Matrix.Translation(-pivot) @ back.matrix
            bpy.context.view_layer.update()
            arm.pose.bones['Hip'].matrix = hip_m
            bpy.context.view_layer.update()

        # Transform rig-space target into current Back-rotated frame for run frames
        palm_target = r_palm + Vector((0.0, bob_y, bob_z))
        sr = arm.matrix_world @ arm.pose.bones['Upperarm.Right'].head
        sl = arm.matrix_world @ arm.pose.bones['Upperarm.Left'].head
        elbow_r_hint = sr + Vector((-0.24, 0.14, -0.22))
        prev_r = _solve_arm(scene, arm, 'Right', palm_target, elbow_r_hint, prev_r)

        # Orient Hand.Right so Reference blade points along w_dir with roll_deg
        up = Vector((0, 0, 1)) if abs(w_dir.z) < 0.94 else Vector((0, -1, 0))
        u0 = w_dir.cross(up).normalized()
        roll_mat = Matrix.Rotation(math.radians(roll_deg), 3, w_dir)
        u_dir = roll_mat @ u0
        desired_ref = _basis_matrix(u_dir, -w_dir)
        desired_hand_world = desired_ref @ hand_to_ref.inverted()
        hand_r = arm.pose.bones['Hand.Right']
        hand_r.matrix = Matrix.Translation(hand_r.matrix.translation) @ (arm.matrix_world.inverted() @ desired_hand_world).to_3x3().to_4x4()
        bpy.context.view_layer.update()

        # Measure actual achieved weapon origin & tip from Reference blade
        eval_ref = ref_obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = eval_ref.to_mesh()
        pts = [eval_ref.matrix_world @ mesh.vertices[i].co for i in (0, 1, 2, 3, 8)]
        eval_ref.to_mesh_clear()
        origin = (pts[0] + pts[1] + pts[2] + pts[3]) * 0.25
        axis = (pts[4] - origin).normalized()
        support_target = origin + axis * spec['support_offset'] + Vector((0.0, 0.0, spec['support_up']))

        elbow_l_hint = sl + Vector((0.24, 0.08, -0.24))
        prev_l = _solve_arm(scene, arm, 'Left', support_target, elbow_l_hint, prev_l)

        # Align Hand.Left smoothly along weapon axis
        hand_l = arm.pose.bones['Hand.Left']
        l_dir = (hand_l.tail - hand_l.head).normalized()
        # Keep existing Hand.Left rotation cleanly pointing toward palm/grip
        hl_actual = arm.matrix_world @ hand_l.head.lerp(hand_l.tail, 0.48)
        err_r = (origin - palm_target).length
        err_l = (hl_actual - support_target).length
        if f in (1, 5, 13, 14, 15, 16):
            print(f'IK [{profile}] f={f:2d} errR={err_r:.4f} errL={err_l:.4f} gripDist={(origin-hl_actual).length:.3f}', flush=True)

        solved[f] = {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy())
                     for pb in arm.pose.bones}

    for f, data in solved.items():
        for name, (loc, quat, scale) in data.items():
            pb = arm.pose.bones[name]
            pb.location, pb.rotation_quaternion, pb.scale = loc, quat, scale
            for path in ('location', 'rotation_quaternion', 'scale'):
                pb.keyframe_insert(data_path=path, frame=f, group=name)
    # Restore boundary frame 17 untouched
    for name, (loc, quat, scale) in orig_poses[17].items():
        pb = arm.pose.bones[name]
        pb.location, pb.rotation_quaternion, pb.scale = loc, quat, scale
        for path in ('location', 'rotation_quaternion', 'scale'):
            pb.keyframe_insert(data_path=path, frame=17, group=name)

    return spec
