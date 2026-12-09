"""Render one Andrew body, body depth, and a movable sword socket.

Offline Blender 4.2/bpy + Pillow + NumPy. The game draws the two test swords
as separate vector assets, using the same projected grip/tip/width positions.
The depth map enables per-pixel body/weapon ordering. 8 directions, 16 base
frames, and 32 running/attack combinations per direction. This is a proof for
one hero and one one-handed sword profile, not a general equipment renderer.
"""
from pathlib import Path
import json
import os
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
profile=os.environ.get('ANDREW_PROFILE','slashing')
category={'piercingshield':'piercing','bluntshield':'blunt','rangedshield':'ranged','castingshield':'casting','pairranged':'pairranged','pairblunt':'blunt','pairpiercing':'piercing','paircasting':'casting','pairslashing':'slashing'}.get(profile,profile)
paired=profile in ('pairranged','pairblunt','pairpiercing','paircasting','pairslashing')
paired_ref=paired and profile!='pairranged'
shielded=profile in ('swordshield','piercingshield','bluntshield','rangedshield','castingshield')
if category not in ('slashing','piercing','swordshield','blunt','ranged','casting','pairranged'): raise ValueError(f'Unknown profile: {profile}')
script=ROOT/({'piercing':'tools/render_flare_andrew_rapier.py','swordshield':'tools/render_flare_andrew_swordshield.py','slashing':'tools/render_flare_andrew_sword.py','blunt':'tools/render_andrew_additional_onehand.py','ranged':'tools/render_andrew_additional_onehand.py','casting':'tools/render_andrew_additional_onehand.py','pairranged':'tools/render_flare_andrew_dual.py'}[category])
source=script.read_text()
if category in ('blunt','ranged','casting'):
    ns={'__file__':str(script),'__name__':'__modular_setup__'}
    ns['__profile_category__']=category
    exec(compile(source,str(script),'exec'),ns)
else:
    marker='\nfor direction in range(8):'
    assert source.count(marker)==1
    ns={'__file__':str(script),'__name__':'__modular_setup__'}
    exec(compile(source.split(marker)[0],str(script),'exec'),ns)
if paired_ref:
    from andrew_modular_pairs import bake_paired_hands, make_left_reference
    ref='Rapier blade' if category=='piercing' else 'Reference blade' if category in ('blunt','casting') else 'Sword tapered blade'
    bake_paired_hands(ns['scene'],ns['arm'],ns['bpy'])
    make_left_reference(ns['scene'],ns['arm'],ns['bpy'],ref,ns['weighted_mesh'],ns['steel'])
if shielded and profile!='swordshield':
    shield_source=(ROOT/'tools/render_flare_andrew_swordshield.py').read_text()
    fragment='# Pose the shield arm'+shield_source.split('# Pose the shield arm',1)[1].split('\nfor direction in range(8):',1)[0]
    exec(compile(fragment,str(ROOT/'tools/render_flare_andrew_swordshield.py'),'exec'),ns)
bpy,scene,arm=ns['bpy'],ns['scene'],ns['arm']
platform,base_rotation,math=ns['platform'],ns['base_rotation'],ns['math']
from bpy_extras.object_utils import world_to_camera_view
from andrew_modular_posture import straighten_running_posture, merged_running_action

# The sword is a rigged measurement tool, NEVER visible in the body render.
for ob in scene.objects:
    if ob.name.startswith(('Sword ','Rapier ','Shield ','Reference ')) or (paired and ob.name.startswith(('Right ','Left '))): ob.hide_render=True

# As in the existing run/attack experiment, bake exact combinations of upper
# body and run-cycle legs; the resulting sheet is still a BODY-only sheet.
def capture(frame):
    scene.frame_set(frame);bpy.context.view_layer.update()
    return {pb.name:(pb.location.copy(),pb.rotation_quaternion.copy(),pb.scale.copy()) for pb in arm.pose.bones}
# Keep a modest running lean while preserving the original leg cycle. Back is
# the rig's root, so the correction keeps Hip and both feet in their old poses.
straighten_running_posture(scene,arm,bpy)
run=[capture(f) for f in range(5,13)]
action=[capture(f) for f in (range(33,37) if profile=='pairranged' else range(13,17))]
lower={b.name for b in arm.data.bones if b.name=='Hip' or 'Hip' in {p.name for p in b.parent_recursive}}
assert 'Upperarm.Right' not in lower and 'Thigh.Right' in lower
for upper in range(4):
    for stride in range(8):
        target=100+upper*8+stride
        # The standing swing has a deep forward root lean. During movement,
        # retain the running torso/legs while the arms execute the swing.
        combined=merged_running_action(run[stride],action[upper],lower)
        for pb in arm.pose.bones:
            loc,quat,scale=combined[pb.name]
            pb.location,pb.rotation_quaternion,pb.scale=loc,quat,scale
            for field in ('location','rotation_quaternion','scale'):
                pb.keyframe_insert(data_path=field,frame=target,group=pb.name)

# Render body RGB and actual depth pass, not a single guessed layer order. Z
# is encoded into RG channels (1/4096 world units) for lossless PNG transport.
scene.view_layers[0].use_pass_z=True
scene.use_nodes=True;scene.render.use_compositing=True
nodes=scene.node_tree.nodes;nodes.clear()
layers=nodes.new('CompositorNodeRLayers')
composite=nodes.new('CompositorNodeComposite')
scene.node_tree.links.new(layers.outputs['Image'],composite.inputs['Image'])
output=nodes.new('CompositorNodeOutputFile')
out=ROOT/('.cache/andrew-modular-render' + ('-'+profile if profile!='slashing' else ''))
out.mkdir(parents=True,exist_ok=True)
output.base_path=str(out);output.format.file_format='OPEN_EXR';output.format.color_mode='RGB';output.format.color_depth='32'
scene.node_tree.links.new(layers.outputs['Depth'],output.inputs[0])

def projected(world):
    p=world_to_camera_view(scene,scene.camera,world)
    return [round(p.x*192,5),round((1-p.y)*192,5),round(p.z,6)]

def pistol_socket(side):
    obj=bpy.data.objects[side+' casing'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=obj.to_mesh()
    p=[obj.matrix_world @ mesh.vertices[i].co for i in range(8)]
    left=(p[3]+p[7])*.5;right=(p[2]+p[6])*.5
    origin=(left+right)*.5;tip=(p[0]+p[1]+p[4]+p[5])*.25
    result={'origin':projected(origin),'tip':projected(tip),'left':projected(left),'right':projected(right)}
    obj.to_mesh_clear()
    return result

def socket():
    if profile=='pairranged': return pistol_socket('Right')
    obj=bpy.data.objects['Rapier blade' if category=='piercing' else 'Reference blade' if category in ('blunt','ranged','casting') else 'Sword tapered blade'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=obj.to_mesh()
    points=[obj.matrix_world @ mesh.vertices[i].co for i in (0,1,2,3,8)]
    left=(points[0]+points[3])*.5
    right=(points[1]+points[2])*.5
    origin=(left+right)*.5
    result={'origin':projected(origin),'tip':projected(points[4]),'left':projected(left),'right':projected(right)}
    obj.to_mesh_clear()
    return result

def left_reference_socket():
    obj=bpy.data.objects['Left reference'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=obj.to_mesh()
    p=[obj.matrix_world @ mesh.vertices[i].co for i in (0,1,2,3,8)]
    left=(p[0]+p[3])*.5;right=(p[1]+p[2])*.5
    result={'origin':projected((left+right)*.5),'tip':projected(p[4]),'left':projected(left),'right':projected(right)}
    obj.to_mesh_clear()
    return result

def shield_socket():
    obj=bpy.data.objects['Shield rim'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=obj.to_mesh()
    points=[obj.matrix_world @ mesh.vertices[i].co for i in range(5)]
    top=(points[0]+points[1])*.5;bottom=points[3]
    origin=(top+bottom)*.5
    left=points[0].lerp(points[4],.83);right=points[1].lerp(points[2],.83)
    result={'origin':projected(origin),'tip':projected(top),'left':projected(left),'right':projected(right)}
    obj.to_mesh_clear()
    return result

metadata={'cell':192,'anchor':[96,159],'depthScale':4096,'base':[[] for _ in range(8)],'run':[[] for _ in range(8)]}
if shielded or paired: metadata['offhand']={mode:[[] for _ in range(8)] for mode in ('base','run')}
for direction in range(8):
    platform.rotation_euler.z=base_rotation-math.radians(45*(direction+1))
    for mode,frames in [('base',list(range(1,13))+list(range(33,37)) if profile=='pairranged' else range(1,17)),('run',range(100,132))]:
        for column,frame in enumerate(frames):
            scene.frame_set(frame);bpy.context.view_layer.update()
            metadata[mode][direction].append(socket())
            if shielded or paired: metadata['offhand'][mode][direction].append(pistol_socket('Left') if profile=='pairranged' else left_reference_socket() if paired_ref else shield_socket())
            stem=f'{mode}-d{direction}-f{column:02}'
            output.file_slots[0].path=stem+'-z-'
            scene.render.filepath=str(out/(stem+'-body.png'))
            bpy.ops.render.render(write_still=True)
            exr=out/f'{stem}-z-{frame:04}.exr'
            depth=bpy.data.images.load(str(exr),check_existing=False)
            arr=np.empty(192*192*4,dtype=np.float32)
            depth.pixels.foreach_get(arr)
            z=arr.reshape((192,192,4))[::-1,:,0]
            # Background is +1e10: encode zero, not an overflowed depth.
            finite=np.isfinite(z) & (z>0) & (z<15.99)
            value=np.zeros((192,192),dtype=np.uint16)
            value[finite]=np.rint(z[finite]*4096).astype(np.uint16)
            rgb=np.zeros((192,192,4),dtype=np.uint8)
            rgb[:,:,0]=(value>>8).astype(np.uint8)
            rgb[:,:,1]=(value&255).astype(np.uint8)
            rgb[:,:,3]=255
            Image.fromarray(rgb,'RGBA').save(out/(stem+'-depth.png'))
            bpy.data.images.remove(depth);exr.unlink()
            print('MODULAR',mode,direction,column,flush=True)
(out/'sockets.json').write_text(json.dumps(metadata,separators=(',',':')))
print('RENDERED modular body, depth and sockets',flush=True)
