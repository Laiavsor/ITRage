"""Experimental sword + shield stance, running and attack frames.

Sword is inherited from the slashing study. The shield is new geometry bound
at the left hand; the left arm is posed into a guarded position in all frames.
This is a visual experiment, not a finished block animation or final lion art.
"""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'tools/render_flare_andrew_sword.py'
source=base.read_text()
marker='\nfor direction in range(8):'
assert source.count(marker)==1
exec(compile(source.split(marker)[0],str(base),'exec'))
OUT=ROOT/'.cache/flare-render-swordshield'
OUT.mkdir(parents=True,exist_ok=True)

# Pose the shield arm in each stance, run and attack frame, retaining the
# independent sword-hand motion. Capture before inserting altered keyframes.
scene.frame_set(1);bpy.context.view_layer.update()
rotate_pose_bone('Upperarm.Left','X',-18)
rotate_pose_bone('Forearm.Left','Z',-16)
guard={name:arm.pose.bones[name].rotation_quaternion.copy() for name in ('Upperarm.Left','Forearm.Left','Hand.Left')}
for frame in range(1,17):
    for name,quat in guard.items():
        pb=arm.pose.bones[name];pb.rotation_quaternion=quat
        pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
scene.frame_set(1);bpy.context.view_layer.update()
pb=arm.pose.bones['Hand.Left']
head=arm.matrix_world @ pb.head;tail=arm.matrix_world @ pb.tail
sx,sy,sz=head.lerp(tail,.48)
body=bpy.data.objects['HumanMale']
deformation=arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ body.matrix_world
inverse=deformation.inverted()
shield_face=material('Shield dark enamel',(.07,.11,.09),.35)

def shield_mesh(name,verts,faces,mats,ids):
    return weighted_mesh(name,[tuple(inverse @ Vector(v)) for v in verts],faces,mats,ids,'Hand.Left')

# Solid tapered plate, with rim, inset and a small crest. Grip remains at hand.
verts=[(sx-.15,sy-.05,sz+.20),(sx+.15,sy-.05,sz+.20),(sx+.15,sy-.05,sz-.04),(sx,sy-.05,sz-.20),(sx-.15,sy-.05,sz-.04),
       (sx-.15,sy+.01,sz+.20),(sx+.15,sy+.01,sz+.20),(sx+.15,sy+.01,sz-.04),(sx,sy+.01,sz-.20),(sx-.15,sy+.01,sz-.04)]
faces=[(0,1,2,3,4),(9,8,7,6,5),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)]
shield_mesh('Shield rim',verts,faces,[bronze],[0]*len(faces))
shield_mesh('Shield inset',[(sx-.118,sy-.054,sz+.165),(sx+.118,sy-.054,sz+.165),(sx+.118,sy-.054,sz-.03),(sx,sy-.054,sz-.16),(sx-.118,sy-.054,sz-.03)],[(0,1,2,3,4)],[shield_face],[0])
shield_mesh('Shield crest',[(sx-.025,sy-.058,sz+.06),(sx+.025,sy-.058,sz+.06),(sx+.035,sy-.058,sz+.02),(sx,sy-.058,sz-.02),(sx-.035,sy-.058,sz+.02)],[(0,1,2,3,4)],[bronze],[0])

for direction in range(8):
    platform.rotation_euler.z=base_rotation-math.radians(45*(direction+1))
    bpy.context.view_layer.update()
    for column, frame in enumerate(range(1,17)):
        scene.frame_set(frame);bpy.context.view_layer.update()
        scene.render.filepath=str(OUT/f'd{direction}-f{column:02}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED',direction,frame,flush=True)
