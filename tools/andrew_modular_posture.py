"""Gentler run posture for the modular one-handed sword experiment.

The source FLARE rig uses Back as the parent of Hip. Rotating Back alone would
rotate the entire lower body and move the feet; preserve the evaluated Hip
matrix before keying both joints, keeping the original leg cycle in place.
"""


def straighten_running_posture(scene, arm, bpy, correction_degrees=12):
    """Bake less forward lean into run frames 5–12, preserving leg poses.

    All other integer frames 1–17 retain their original poses. Capture all
    frames before writing keys so standing and attack sprites do not shift
    when Blender recomputes interpolation handles.
    """
    import math
    from mathutils import Matrix
    names=('Back','Hip')
    poses={}
    for frame in range(1,18):
        scene.frame_set(frame);bpy.context.view_layer.update()
        if 5<=frame<=12:
            hip_matrix=arm.pose.bones['Hip'].matrix.copy()
            # Rotate the torso around the hip joint, not around Back's own
            # head. The connected Hip cannot translate independently.
            pivot=hip_matrix.translation.copy()
            back=arm.pose.bones['Back']
            back.matrix=(Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-correction_degrees),4,'X')
                         @ Matrix.Translation(-pivot) @ back.matrix)
            bpy.context.view_layer.update()
            arm.pose.bones['Hip'].matrix=hip_matrix
            bpy.context.view_layer.update()
        poses[frame]={name:(arm.pose.bones[name].location.copy(),
                            arm.pose.bones[name].rotation_quaternion.copy(),
                            arm.pose.bones[name].scale.copy()) for name in names}
    for frame, data in poses.items():
        for name,(location,rotation,scale) in data.items():
            pb=arm.pose.bones[name]
            pb.location,pb.rotation_quaternion,pb.scale=location,rotation,scale
            for path in ('location','rotation_quaternion','scale'):
                pb.keyframe_insert(data_path=path,frame=frame,group=name)


def merged_running_action(run_pose,action_pose,lower):
    """Use run torso/legs with the attack's upper-body/arm animation.

    Back is parent of both Hip and the arms, so keeping the running Back pose
    prevents the standing swing's heavy root lean/translation on the run while
    preserving the attack's arm movement relative to that torso.
    """
    return {name: (run_pose[name] if name=='Back' or name in lower else values)
            for name,values in action_pose.items()}
