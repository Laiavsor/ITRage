"""Experimental FLARE-derived sprite rendering, requires Blender 4.2 bpy.

The model is *not* a finished Andrew. See docs/flare-redraw-study.md.
Source .blend files are downloaded with tools/get_flare_model_sources.sh.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
p = ROOT / '.cache/flare-models'
OUT = ROOT / '.cache/flare-render'
OUT.mkdir(parents=True, exist_ok=True)
# Preserve frame-1 world transform of the weapon in its source scene.
bpy.ops.wm.open_mainfile(filepath=str(p/'mace.blend')); bpy.context.scene.frame_set(1)
weapon_world=bpy.data.objects['IronMaceHigh'].matrix_world.copy()
bpy.ops.wm.open_mainfile(filepath=str(p/'plate_cuirass.blend'));scene=bpy.context.scene;arm=bpy.data.objects['MaleArm']
for n in ['HumanMale.001','ShadowPlane']:
 bpy.data.objects[n].hide_render=True
parts=[('plate_boots','HumanMale'),('plate_greaves','HumanMale'),('plate_gauntlets','HumanMale'),('male_head1','MaleHead1'),('mace','IronMaceHigh')]
for fn, name in parts:
 with bpy.data.libraries.load(str(p/(fn+'.blend')),link=False) as (src,dst): dst.objects=[name]
 ob=dst.objects[0];ob.name='Andrew_'+fn;scene.collection.objects.link(ob)
 if fn!='mace':
  for m in ob.modifiers:
   if m.type=='ARMATURE':m.object=arm
 else:
  inv=ob.matrix_parent_inverse.copy();ob.parent=arm;ob.parent_type='BONE';ob.parent_bone='Hand.Right';ob.matrix_parent_inverse=inv
  scene.frame_set(1);bpy.context.view_layer.update()
  parent_matrix=ob.matrix_world @ ob.matrix_basis.inverted() @ ob.matrix_parent_inverse.inverted()
  ob.matrix_parent_inverse=parent_matrix.inverted() @ weapon_world @ ob.matrix_basis.inverted()
  for slot in ob.material_slots:slot.material=bpy.data.materials.get('Steel')
# create intentional new materials for body, metal, hair, skin.
def material(name, color, metallic=0, rough=.65):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Metallic'].default_value=metallic;b.inputs['Roughness'].default_value=rough
 return m
steel=material('ITR dark steel',(.14,.17,.16),.42)
bronze=material('ITR worn bronze',(.29,.16,.065),.5)
leather=material('ITR black leather',(.035,.025,.020))
skin=material('ITR skin',(.55,.31,.18))
hair=material('ITR hair beard',(.026,.015,.009))
linen=material('ITR linen',(.12,.105,.08))
for ob in list(scene.objects):
 if ob.type!='MESH' or ob.hide_render:continue
 for slot in ob.material_slots:
  n=slot.material.name if slot.material else ''
  if n.startswith(('Steel','Iron','Metal')):slot.material=steel
  elif n.startswith(('Leather','LightLeather','Black')):slot.material=leather
  elif n.startswith(('Skin',)):slot.material=skin
  elif n.startswith(('DarkHair',)):slot.material=hair
  elif n.startswith(('WhiteCloth','TanCloth','BlueCloth')):slot.material=linen
 if ob.name=='HumanMale':
  idx=len(ob.data.materials);ob.data.materials.append(bronze)
  for face in ob.data.polygons:
   c=sum((ob.data.vertices[i].co for i in face.vertices),Vector())/len(face.vertices)
   if ob.material_slots[face.material_index].material == steel and (abs(c.x)>.32 and c.z>.35 or abs(c.x)>.20 and c.z>.55):face.material_index=idx
# Darken lower forward head faces to form a compact beard; skin mesh is unchanged elsewhere.
head=bpy.data.objects['Andrew_male_head1']; head.data.materials.append(hair); beard_index=len(head.data.materials)-1
for face in head.data.polygons:
 c=sum((head.data.vertices[i].co for i in face.vertices),Vector())/len(face.vertices)
 if head.material_slots[face.material_index].material == skin and c.z < .704 and c.y < -.02: face.material_index=beard_index
# A bevelled hardware plate and three status lights, bound to the same Back bone
# as the original torso. These surfaces are new geometry rather than colour grading.
def detail(name, verts, color):
 mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts, [], [(0,1,2,3)]); mesh.update()
 ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob)
 ob.matrix_world=bpy.data.objects['HumanMale'].matrix_world.copy()
 ob.data.materials.append(color)
 group=ob.vertex_groups.new(name='Back');group.add([0,1,2,3],1.0,'REPLACE')
 mod=ob.modifiers.new('FLARE armature','ARMATURE');mod.object=arm
 return ob
panel=material('ITR electronics panel',(.02,.035,.027))
light=material('ITR indicator',(.035,.5,.3))
bs=light.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.01,.18,.09,1);bs.inputs['Emission Strength'].default_value=.4
detail('Andrew breastplate module',[(-.07,-.150,.31),(.07,-.150,.31),(.07,-.150,.39),(-.07,-.150,.39)],panel)
for i in range(3):
 x=-.048+i*.033
 detail('Indicator '+str(i),[(x,-.152,.325),(x+.012,-.152,.325),(x+.012,-.152,.34),(x,-.152,.34)],light)
scene.render.engine='CYCLES' ;scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=4
scene.render.resolution_x=192;scene.render.resolution_y=192;scene.render.resolution_percentage=100;scene.render.film_transparent=True
scene.camera.data.ortho_scale=3.2
for ob in scene.objects:
 if ob.type=='LIGHT':ob.data.energy *= 4
scene.world.color=(.2,.2,.2)
scene.view_settings.view_transform='Standard';scene.view_settings.look='Medium High Contrast'
# The upstream renderer first rotates the platform -45 degrees, then renders
# the whole sequence, repeating in 45-degree steps for the eight views.
platform = bpy.data.objects['RenderPlatform']
base_rotation = platform.rotation_euler.z
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
from bpy_extras.object_utils import world_to_camera_view
for direction in range(8):
 platform.rotation_euler.z = base_rotation - math.radians(45 * (direction + 1))
 bpy.context.view_layer.update()
 point=world_to_camera_view(scene,scene.camera,Vector((0,0,0)))
 print('ANCHOR',direction,round(point.x*192,2),round((1-point.y)*192,2),flush=True)
 for frame in range(1, 17):
  scene.frame_set(frame)
  scene.render.filepath=str(OUT / f'd{direction}-f{frame-1:02}.png')
  bpy.ops.render.render(write_still=True)
  print('RENDERED',direction,frame,flush=True)
