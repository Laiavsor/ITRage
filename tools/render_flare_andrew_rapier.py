"""Experimental one-handed piercing weapon and distinct thrusting poses.

Uses the same FLARE-derived model; it is not a final animation pack.
"""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
base=ROOT/'tools/render_flare_andrew_sword.py'
source=base.read_text()
marker='\nfor direction in range(8):'
assert source.count(marker)==1
exec(compile(source.split(marker)[0],str(base),'exec'))
for ob in scene.objects:
    if ob.name.startswith('Sword '): ob.hide_render=True
OUT=ROOT/'.cache/flare-render-rapier'
OUT.mkdir(parents=True,exist_ok=True)

# Make a true linear thrust, not a rotated copy of the slashing action.
# The source slash moved the torso, shoulder and sword point laterally. These
# solved shoulder/elbow poses keep the body steady and move the hand forward;
# the wrist orientation is held constant so the blade points toward the target.
# Quaternions were solved against the source rig and are embedded for reproducible
# renders without requiring an IK solver at runtime or during regeneration.
from mathutils import Quaternion
scene.frame_set(1);bpy.context.view_layer.update()
base_pose={pb.name:(pb.location.copy(),pb.rotation_quaternion.copy(),pb.scale.copy()) for pb in arm.pose.bones}
hand_orientation=arm.pose.bones['Hand.Right'].matrix.to_quaternion()
angles={
    13:((.7507783,.0083143,.0798358,.6556593),(.7614427,.6337084,-.0272543,.1337012)),
    14:((.6764855,.2131261,.1698380,.6841781),(.8909763,.4356121,.0013458,.1280690)),
    15:((.5365834,.4572383,.2757854,.6534171),(.9988233,-.0022600,.0263963,.0406219)),
    16:((.7507783,.0083143,.0798358,.6556593),(.7614427,.6337084,-.0272543,.1337012)),
}
poses={}
for frame,(upper,forearm) in angles.items():
    for name,(loc,quat,scale) in base_pose.items():
        pb=arm.pose.bones[name];pb.location=loc;pb.rotation_quaternion=quat;pb.scale=scale
    arm.pose.bones['Upperarm.Right'].rotation_quaternion=Quaternion(upper)
    arm.pose.bones['Forearm.Right'].rotation_quaternion=Quaternion(forearm)
    bpy.context.view_layer.update()
    hand=arm.pose.bones['Hand.Right']
    hand.matrix=Matrix.Translation(hand.matrix.translation) @ hand_orientation.to_matrix().to_4x4()
    bpy.context.view_layer.update()
    poses[frame]={pb.name:(pb.location.copy(),pb.rotation_quaternion.copy(),pb.scale.copy()) for pb in arm.pose.bones}
# Keep unchanged boundary frames, so these keys do not alter the run cycle.
for frame in (12,17):
    scene.frame_set(frame);bpy.context.view_layer.update()
    poses[frame]={pb.name:(pb.location.copy(),pb.rotation_quaternion.copy(),pb.scale.copy()) for pb in arm.pose.bones}
for frame,values in poses.items():
    for name,(loc,quat,scale) in values.items():
        pb=arm.pose.bones[name];pb.location=loc;pb.rotation_quaternion=quat;pb.scale=scale
        for path in ('location','rotation_quaternion','scale'):
            pb.keyframe_insert(data_path=path,frame=frame,group=name)

# Calibrate the grip and point in the extended strike frame: the blade faces
# rig-forward in that pose, then follows the same hand bone in all other poses.
scene.frame_set(15);bpy.context.view_layer.update()
pb=arm.pose.bones['Hand.Right']
head=arm.matrix_world @ pb.head;tail=arm.matrix_world @ pb.tail
x,y,z=head.lerp(tail,.48)
body=bpy.data.objects['HumanMale']
deformation=arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ body.matrix_world
inv=deformation.inverted()

# Thin thrusting blade, guard and grip attach to the same right-hand bone.
box('Rapier grip',(x-.018,y-.055,z-.02),(x+.018,y+.10,z+.02),leather)
box('Rapier pommel',(x-.027,y+.09,z-.027),(x+.027,y+.13,z+.027),bronze)
box('Rapier guard',(x-.095,y-.075,z-.028),(x+.095,y-.045,z+.028),bronze)
verts=[(x-.018,y-.07,z-.012),(x+.018,y-.07,z-.012),(x+.018,y-.07,z+.012),(x-.018,y-.07,z+.012),
       (x-.009,y-.60,z-.006),(x+.009,y-.60,z-.006),(x+.009,y-.60,z+.006),(x-.009,y-.60,z+.006),
       (x,y-.66,z)]
faces=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,8,5),(5,8,6),(6,8,7),(7,8,4)]
sword_mesh('Rapier blade',verts,faces,[blade_metal,blade_ridge],[0,1,0,0,1,0,1,0,1])


for direction in range(8):
    platform.rotation_euler.z=base_rotation-math.radians(45*(direction+1))
    bpy.context.view_layer.update()
    for column, frame in enumerate(range(1,17)):
        scene.frame_set(frame);bpy.context.view_layer.update()
        scene.render.filepath=str(OUT/f'd{direction}-f{column:02}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED',direction,frame,flush=True)
