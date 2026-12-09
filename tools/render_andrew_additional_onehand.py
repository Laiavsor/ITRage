"""Draft one-hand bone motions + invisible reference geometry for modular render.

Experimental poses for empty offhand: FLARE mace, a one-handed recoil and a
casting gesture. Outputs are body-only, not final hand-painted animations.
"""
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
profile=globals().get('__profile_category__',os.environ['ANDREW_PROFILE'])
if profile not in ('blunt','ranged','casting'): raise ValueError(profile)
base=ROOT/'tools/render_flare_andrew_v2.py'
source=base.read_text();marker='\nfor direction in range(8):'
assert source.count(marker)==1
exec(compile(source.split(marker)[0],str(base),'exec'))
bpy.data.objects['Andrew_mace'].hide_render=True

# Separate stances: firearm aims the right arm forward; casting raises it.
# Actions use independent keyed recoil / gesture rather than the mace swing.
if profile in ('ranged','casting'):
    poses={}
    for frame in range(1,13):
        scene.frame_set(frame);bpy.context.view_layer.update()
        amount=1 if frame<=4 else .75
        if profile=='ranged':
            rotate_pose_bone('Upperarm.Right','Z',75*amount)
            rotate_pose_bone('Upperarm.Right','X',-24*amount)
        else:
            rotate_pose_bone('Upperarm.Right','Z',48*amount)
            rotate_pose_bone('Upperarm.Right','X',-46*amount)
        poses[frame]={n:arm.pose.bones[n].rotation_quaternion.copy() for n in ('Upperarm.Right','Forearm.Right','Hand.Right')}
    for frame,values in poses.items():
        for name,quat in values.items():
            pb=arm.pose.bones[name];pb.rotation_quaternion=quat
            pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
    scene.frame_set(1);bpy.context.view_layer.update()
    pose={pb.name:(pb.location.copy(),pb.rotation_quaternion.copy(),pb.scale.copy()) for pb in arm.pose.bones}
    for frame in range(13,17):
        for name,(loc,quat,scale) in pose.items():
            pb=arm.pose.bones[name];pb.location=loc;pb.rotation_quaternion=quat;pb.scale=scale
        bpy.context.view_layer.update()
        phase=frame-13
        if profile=='ranged':
            rotate_pose_bone('Hand.Right','X',(0,18,9,0)[phase])
        else:
            rotate_pose_bone('Upperarm.Right','Z',(0,18,35,0)[phase])
            rotate_pose_bone('Forearm.Right','X',(0,-12,-26,0)[phase])
        for pb in arm.pose.bones:
            for field in ('location','rotation_quaternion','scale'):
                pb.keyframe_insert(data_path=field,frame=frame,group=pb.name)

# A small invisible rigged calibration mesh: base corners and tip. Its plane
# tracks the right hand; item PNGs remain separate and interchangeable.
scene.frame_set(1);bpy.context.view_layer.update()
pb=arm.pose.bones['Hand.Right'];head=arm.matrix_world@pb.head;tail=arm.matrix_world@pb.tail
x,y,z=head.lerp(tail,.48)
body=bpy.data.objects['HumanMale']
deformation=arm.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@arm.matrix_world.inverted()@body.matrix_world
inv=deformation.inverted()
length={'blunt':.57,'casting':.50,'ranged':.30}[profile]
verts=[(x-.052,y-.07,z-.018),(x+.052,y-.07,z-.018),(x+.052,y-.07,z+.018),(x-.052,y-.07,z+.018),
       (x-.034,y-length*.8,z-.012),(x+.034,y-length*.8,z-.012),(x+.034,y-length*.8,z+.012),(x-.034,y-length*.8,z+.012),
       (x,y-length,z)]
faces=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,8,5),(5,8,6),(6,8,7),(7,8,4)]
weighted_mesh('Reference blade',[tuple(inv@Vector(v)) for v in verts],faces,[steel],[0]*len(faces),'Hand.Right')
