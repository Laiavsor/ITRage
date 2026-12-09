"""Experimental dual-wield posing from the same category's one-hand action.

Reflect the animated right arm about the armature's sagittal plane, adjusting
for differences between left/right rest-bone bases. During the combined attack
the second hand follows the same four phases with a one-frame offset. The
result is a provisional animation, not a final authored dual-wield set.
"""
from mathutils import Matrix


def bake_paired_hands(scene, arm, bpy):
    mirror=Matrix.Diagonal((-1,1,1,1))
    names=('Upperarm','Forearm','Hand')
    # Capture before inserting keys, so interpolation cannot contaminate input.
    right={}
    for frame in range(1,17):
        scene.frame_set(frame);bpy.context.view_layer.update()
        right[frame]={name:arm.pose.bones[name+'.Right'].matrix.copy() for name in names}
    rest={name:(arm.data.bones[name+'.Right'].matrix_local.copy(),arm.data.bones[name+'.Left'].matrix_local.copy()) for name in names}
    values={}
    for frame in range(1,17):
        scene.frame_set(frame);bpy.context.view_layer.update()
        # Start the offhand one phase later for a coordinated, alternating pair.
        source=frame if frame<=12 else (16,13,14,15)[frame-13]
        for name in names:
            r,l=rest[name]
            target=mirror @ right[source][name] @ r.inverted() @ mirror @ l
            arm.pose.bones[name+'.Left'].matrix=target
            bpy.context.view_layer.update()
        values[frame]={name:arm.pose.bones[name+'.Left'].rotation_quaternion.copy() for name in names}
    for frame,quaternions in values.items():
        for name,q in quaternions.items():
            pb=arm.pose.bones[name+'.Left'];pb.rotation_quaternion=q
            pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=pb.name)


def make_left_reference(scene, arm, bpy, reference_name, weighted_mesh, material):
    """Mirror the source reference around armature centre and bind to left hand."""
    mirror=Matrix.Diagonal((-1,1,1,1))
    scene.frame_set(1);bpy.context.view_layer.update()
    obj=bpy.data.objects[reference_name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=obj.to_mesh()
    mirrored=[arm.matrix_world @ mirror @ arm.matrix_world.inverted() @ obj.matrix_world @ v.co for v in mesh.vertices]
    faces=[tuple(p.vertices) for p in mesh.polygons]
    obj.to_mesh_clear()
    pb=arm.pose.bones['Hand.Left'];body=bpy.data.objects['HumanMale']
    deformation=arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ body.matrix_world
    inv=deformation.inverted()
    weighted_mesh('Left reference',[tuple(inv @ p) for p in mirrored],faces,[material],[0]*len(faces),'Hand.Left')
