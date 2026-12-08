"""Experimental one-handed slashing sword on the FLARE-derived Andrew rig.

New sword geometry and modified cutting poses; not the final graphics-card
sword or a finished combat animation. Requires the v2 source models and bpy.
"""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
base = ROOT / 'tools/render_flare_andrew_v2.py'
source = base.read_text()
marker = '\nfor direction in range(8):'
assert source.count(marker) == 1
# Reuse the approved v2 character setup while replacing the weapon and motion.
exec(compile(source.split(marker)[0], str(base), 'exec'))
bpy.data.objects['Andrew_mace'].hide_render = True
OUT = ROOT / '.cache/flare-render-sword'
OUT.mkdir(parents=True, exist_ok=True)

# Apply a distinct cutting motion instead of just attaching a sword to the
# unmodified mace swing. Save pose keys after capturing all source frames.
poses = {}
for frame in range(12, 18):
    scene.frame_set(frame); bpy.context.view_layer.update()
    angle = {13:-12, 14:18, 15:42, 16:-12}.get(frame, 0)
    bend = {13:-12, 14:-28, 15:8, 16:0}.get(frame, 0)
    if angle: rotate_pose_bone('Upperarm.Right', 'Z', angle)
    if bend: rotate_pose_bone('Forearm.Right', 'X', bend)
    poses[frame] = {name: arm.pose.bones[name].rotation_quaternion.copy()
                    for name in ('Upperarm.Right','Forearm.Right')}
for frame, data in poses.items():
    for name, quat in data.items():
        pb=arm.pose.bones[name]; pb.rotation_quaternion=quat
        pb.keyframe_insert(data_path='rotation_quaternion', frame=frame, group=name)

scene.frame_set(1); bpy.context.view_layer.update()
pb=arm.pose.bones['Hand.Right']
head=arm.matrix_world @ pb.head; tail=arm.matrix_world @ pb.tail
x,y,z=head.lerp(tail,.48)
body=bpy.data.objects['HumanMale']
deformation=arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ body.matrix_world
inv=deformation.inverted()
blade_metal=material('Sword light steel',(.32,.37,.34),.55)
blade_ridge=material('Sword dark bevel',(.13,.18,.16),.55)

def sword_mesh(name, verts, faces, mats, indices):
    return weighted_mesh(name, [tuple(inv @ Vector(v)) for v in verts], faces, mats, indices, 'Hand.Right')

def box(name, lo, hi, mat):
    x0,y0,z0=lo;x1,y1,z1=hi
    verts=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    sword_mesh(name, verts, faces, [mat], [0]*len(faces))

# Handle, guard, and a tapered double-edged blade, joined to the hand bone.
box('Sword handle',(x-.027,y-.045,z-.028),(x+.027,y+.12,z+.028),leather)
box('Sword pommel',(x-.035,y+.105,z-.035),(x+.035,y+.145,z+.035),bronze)
box('Sword guard',(x-.115,y-.075,z-.035),(x+.115,y-.035,z+.035),bronze)
verts=[(x-.052,y-.07,z-.018),(x+.052,y-.07,z-.018),(x+.052,y-.07,z+.018),(x-.052,y-.07,z+.018),
       (x-.034,y-.48,z-.012),(x+.034,y-.48,z-.012),(x+.034,y-.48,z+.012),(x-.034,y-.48,z+.012),
       (x,y-.59,z)]
faces=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,8,5),(5,8,6),(6,8,7),(7,8,4)]
sword_mesh('Sword tapered blade',verts,faces,[blade_metal,blade_ridge],[0,1,0,0,1,0,1,0,1])

for direction in range(8):
    platform.rotation_euler.z=base_rotation-math.radians(45*(direction+1))
    bpy.context.view_layer.update()
    for column, frame in enumerate(range(1,17)):
        scene.frame_set(frame); bpy.context.view_layer.update()
        scene.render.filepath=str(OUT/f'd{direction}-f{column:02}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED',direction,frame,flush=True)
