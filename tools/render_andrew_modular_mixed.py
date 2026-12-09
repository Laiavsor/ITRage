"""Modular mace + offhand pistol: body, depth and independent hand sockets.

Four main and four offhand actions are each combined with eight run phases;
models stay interchangeable 2D layers. This is a draft, not a finished rig.
"""
from pathlib import Path
import json
import numpy as np
import bpy
from PIL import Image
from bpy_extras.object_utils import world_to_camera_view
from andrew_modular_posture import straighten_running_posture,merged_running_action
ROOT=Path(__file__).resolve().parents[1]
script=ROOT/'tools/render_flare_andrew_mixed.py';source=script.read_text();marker='\nfor direction in range(8):'
assert source.count(marker)==1
ns={'__name__':'__mixed_modular__','__file__':str(script)}
exec(compile(source.split(marker)[0],str(script),'exec'),ns)
bpy,scene,arm=ns['bpy'],ns['scene'],ns['arm'];platform,rotation,math=ns['platform'],ns['base_rotation'],ns['math'];Vector=ns['Vector']
# A rigged, invisible reference in the mace hand: no item baked in the body.
scene.frame_set(1);bpy.context.view_layer.update()
pb=arm.pose.bones['Hand.Right'];x,y,z=(arm.matrix_world @ pb.head).lerp(arm.matrix_world @ pb.tail,.48)
body=bpy.data.objects['HumanMale'];inv=(arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ body.matrix_world).inverted()
verts=[(x-.052,y-.07,z-.018),(x+.052,y-.07,z-.018),(x+.052,y-.07,z+.018),(x-.052,y-.07,z+.018),
       (x-.034,y-.48,z-.012),(x+.034,y-.48,z-.012),(x+.034,y-.48,z+.012),(x-.034,y-.48,z+.012),(x,y-.57,z)]
faces=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,8,5),(5,8,6),(6,8,7),(7,8,4)]
ns['weighted_mesh']('Right reference',[tuple(inv@Vector(v)) for v in verts],faces,[ns['steel']],[0]*len(faces),'Hand.Right')
for ob in scene.objects:
    if ob.name=='Andrew_mace' or ob.name.startswith(('Left ','Right reference')):ob.hide_render=True

def capture(frame):
    scene.frame_set(frame);bpy.context.view_layer.update()
    return {pb.name:(pb.location.copy(),pb.rotation_quaternion.copy(),pb.scale.copy()) for pb in arm.pose.bones}
straighten_running_posture(scene,arm,bpy)
run=[capture(f) for f in range(5,13)];main=[capture(f) for f in range(13,17)];off=[capture(f) for f in range(33,37)]
lower={b.name for b in arm.data.bones if b.name=='Hip' or 'Hip' in {p.name for p in b.parent_recursive}}
for action,poses in enumerate((main,off)):
    for upper in range(4):
        for stride in range(8):
            target=100+action*32+upper*8+stride
            combined=merged_running_action(run[stride],poses[upper],lower)
            for pb in arm.pose.bones:
                pb.location,pb.rotation_quaternion,pb.scale=combined[pb.name]
                for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=target,group=pb.name)
scene.view_layers[0].use_pass_z=True;scene.use_nodes=True;scene.render.use_compositing=True
nodes=scene.node_tree.nodes;nodes.clear();layers=nodes.new('CompositorNodeRLayers');composite=nodes.new('CompositorNodeComposite');scene.node_tree.links.new(layers.outputs['Image'],composite.inputs['Image']);output=nodes.new('CompositorNodeOutputFile')
out=ROOT/'.cache/andrew-modular-render-mixed';out.mkdir(parents=True,exist_ok=True);output.base_path=str(out);output.format.file_format='OPEN_EXR';output.format.color_mode='RGB';output.format.color_depth='32';scene.node_tree.links.new(layers.outputs['Depth'],output.inputs[0])
def project(p):
    a=world_to_camera_view(scene,scene.camera,p);return [round(a.x*192,5),round((1-a.y)*192,5),round(a.z,6)]
def socket(name):
    obj=bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=obj.to_mesh();p=[obj.matrix_world@v.co for v in mesh.vertices]
    if name=='Right reference':
        left=(p[0]+p[3])*.5;right=(p[1]+p[2])*.5;tip=p[8]
    else:
        left=(p[3]+p[7])*.5;right=(p[2]+p[6])*.5;tip=(p[0]+p[1]+p[4]+p[5])*.25
    result={k:project(v) for k,v in {'origin':(left+right)*.5,'tip':tip,'left':left,'right':right}.items()};obj.to_mesh_clear();return result
modes={'base':list(range(1,17))+list(range(33,37)),'run':range(100,132),'offrun':range(132,164)}
metadata={'cell':192,'anchor':[96,159],'depthScale':4096,**{m:[[] for _ in range(8)] for m in modes},'offhand':{m:[[] for _ in range(8)] for m in modes}}
for direction in range(8):
    platform.rotation_euler.z=rotation-math.radians(45*(direction+1))
    for mode,frames in modes.items():
        for col,frame in enumerate(frames):
            scene.frame_set(frame);bpy.context.view_layer.update();metadata[mode][direction].append(socket('Right reference'));metadata['offhand'][mode][direction].append(socket('Left casing'))
            stem=f'{mode}-d{direction}-f{col:02}';output.file_slots[0].path=stem+'-z-';scene.render.filepath=str(out/(stem+'-body.png'));bpy.ops.render.render(write_still=True)
            exr=out/f'{stem}-z-{frame:04}.exr';depth=bpy.data.images.load(str(exr),check_existing=False);arr=np.empty(192*192*4,dtype=np.float32);depth.pixels.foreach_get(arr);z=arr.reshape((192,192,4))[::-1,:,0]
            finite=np.isfinite(z)&(z>0)&(z<15.99);v=np.zeros((192,192),dtype=np.uint16);v[finite]=np.rint(z[finite]*4096).astype(np.uint16);rgb=np.zeros((192,192,4),dtype=np.uint8);rgb[:,:,0]=(v>>8).astype(np.uint8);rgb[:,:,1]=(v&255).astype(np.uint8);rgb[:,:,3]=255
            Image.fromarray(rgb,'RGBA').save(out/(stem+'-depth.png'));bpy.data.images.remove(depth);exr.unlink();print('MIXED',mode,direction,col,flush=True)
(out/'sockets.json').write_text(json.dumps(metadata,separators=(',',':')))
