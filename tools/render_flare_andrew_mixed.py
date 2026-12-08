"""Experimental FLARE-derived sprite rendering, requires Blender 4.2 bpy.

Mace plus offhand pistol experiment. See docs/andrew-animation-progress.md.
Source .blend files are downloaded with tools/get_flare_model_sources.sh.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
p = ROOT / '.cache/flare-models'
OUT = ROOT / '.cache/flare-render-mixed'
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
   if ob.material_slots[face.material_index].material == steel and abs(c.x)>.35 and c.z>.51:face.material_index=idx
# Fine irregular material variation adds worn surface, rather than a flat colour.
def texture_metal(m, base):
 nodes=m.node_tree.nodes; links=m.node_tree.links; principled=nodes.get('Principled BSDF')
 noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=60;noise.inputs['Roughness'].default_value=.8
 ramp=nodes.new('ShaderNodeValToRGB')
 ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=(*(v*.48 for v in base),1)
 ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=(*(min(1,v*1.18) for v in base),1)
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.025
 links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],principled.inputs['Base Color'])
 links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],principled.inputs['Normal'])
texture_metal(steel,(.14,.17,.16));texture_metal(bronze,(.29,.16,.065))
# Darken lower forward head faces to form a compact beard; skin mesh is unchanged elsewhere.
head=bpy.data.objects['Andrew_male_head1']; head.data.materials.append(hair); beard_index=len(head.data.materials)-1
for face in head.data.polygons:
 c=sum((head.data.vertices[i].co for i in face.vertices),Vector())/len(face.vertices)
 if head.material_slots[face.material_index].material == skin and c.z < .704 and c.y < -.02: face.material_index=beard_index
# A small hardware plate and three status lights, bound to the same Back bone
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
# Sculpt small, bevel-like armour details directly on the shared animated rig.
# This is a model-based prototype, not hand-painted sprite retouching.
from math import sin, cos, pi

def weighted_mesh(name, vertices, faces, materials, face_materials, bone):
    me=bpy.data.meshes.new(name);me.from_pydata(vertices, [], faces);me.update()
    ob=bpy.data.objects.new(name, me);scene.collection.objects.link(ob)
    ob.matrix_world=bpy.data.objects['HumanMale'].matrix_world.copy()
    for mat in materials: me.materials.append(mat)
    for poly,index in zip(me.polygons,face_materials): poly.material_index=index
    ob.vertex_groups.new(name=bone).add(list(range(len(vertices))),1,'REPLACE')
    mod=ob.modifiers.new('Flare rig','ARMATURE');mod.object=arm
    return ob

def pauldron(side):
    # Rings deliberately share vertices; a single deformation drives the pad.
    verts=[]; faces=[]; bands=[]
    n=16; rings=9
    for j in range(rings+1):
        theta=pi*j/rings
        for i in range(n):
            phi=2*pi*i/n
            verts.append((side*(.235+.15*sin(theta)*cos(phi)),
                          .02+.135*sin(theta)*sin(phi), .49+.12*cos(theta)))
    for j in range(rings):
        for i in range(n):
            faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
            bands.append(1 if j in (0,1,7,8) else 0)
    return weighted_mesh('Rimmed shoulder '+str(side),verts,faces,[steel,bronze],bands,'Upperarm.Left' if side>0 else 'Upperarm.Right')
pauldron(-1);pauldron(1)

# Contrasting layered breastplate: top and lower lip are warm metal, middle
# contains a dark plate and small lights. The Back group follows torso motion.
def poly(name,coords,material,bone='Back'):
    return weighted_mesh(name,coords,[tuple(range(len(coords)))],[material],[0],bone)
bronze_trim=material('ITR worn brass rim',(.36,.20,.08),.5)
panel_metal=material('ITR chest panel steel',(.065,.095,.09),.45)
poly('Copper chest border',[(-.145,-.162,.51),(.145,-.162,.51),(.125,-.155,.40),(.07,-.155,.355),(-.07,-.155,.355),(-.125,-.155,.40)],bronze_trim)
poly('Chest inset',[(-.12,-.166,.49),(.12,-.166,.49),(.10,-.16,.41),(.06,-.16,.38),(-.06,-.16,.38),(-.10,-.16,.41)],panel_metal)
# Thin brass segments and green status marks at a readable sprite scale.
poly('Chest rail upper',[(-.095,-.170,.465),(.095,-.170,.465),(.095,-.170,.472),(-.095,-.170,.472)],bronze)
poly('Chest rail lower',[(-.075,-.166,.405),(.075,-.166,.405),(.075,-.166,.412),(-.075,-.166,.412)],bronze)
for i in range(3):
 x=-.06+i*.045
 poly('Chest status '+str(i),[(x,-.172,.43),(x+.018,-.172,.43),(x+.018,-.172,.447),(x,-.172,.447)],light)
# Beard is new geometry attached to the head rather than a face-wide tint.
poly('Beard silhouette',[(-.058,-.102,.695),(.058,-.102,.695),(.045,-.102,.656),(.022,-.09,.64),(-.022,-.09,.64),(-.045,-.102,.656)],hair,'Head')

scene.render.engine='CYCLES'  ;scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=4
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
from mathutils import Matrix

def rotate_pose_bone(name, axis, angle):
 pb = arm.pose.bones[name]
 pivot = pb.matrix.translation.copy()
 pb.matrix = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(angle), 4, axis) @ Matrix.Translation(-pivot) @ pb.matrix
 bpy.context.view_layer.update()
# Bake the stance edit into a private action. Merely assigning pose matrices
# before render is not enough: Blender re-evaluates animation at render time.
arm.animation_data.action = arm.animation_data.action.copy()
scene.frame_set(1); bpy.context.view_layer.update()
baseline_hand = {name: (arm.matrix_world @ arm.pose.bones[name].head).copy() for name in ('Hand.Right', 'Hand.Left')}
new_poses = {}
for frame in range(1, 6):
 scene.frame_set(frame); bpy.context.view_layer.update()
 if frame <= 4:
  rotate_pose_bone('Upperarm.Right', 'Z', -20)
  rotate_pose_bone('Upperarm.Left', 'X', -30)
 new_poses[frame] = {name: arm.pose.bones[name].rotation_quaternion.copy()
                     for name in ('Upperarm.Right', 'Upperarm.Left')}
for frame, poses in new_poses.items():
 for name, quat in poses.items():
  pb = arm.pose.bones[name]
  pb.rotation_quaternion = quat
  pb.keyframe_insert(data_path='rotation_quaternion', frame=frame, group=name)
# Ease the adjusted guard into the original attack and back again. Capture
# unmodified boundary frames 12/17 so this does not rewrite the run or block.
attack_poses = {}
for frame in range(12, 18):
 scene.frame_set(frame); bpy.context.view_layer.update()
 amount = {13: .65, 14: .35, 16: .5}.get(frame, 0)
 if amount:
  rotate_pose_bone('Upperarm.Right', 'Z', -20 * amount)
  rotate_pose_bone('Upperarm.Left', 'X', -30 * amount)
 attack_poses[frame] = {name: arm.pose.bones[name].rotation_quaternion.copy()
                        for name in ('Upperarm.Right', 'Upperarm.Left')}
for frame, poses in attack_poses.items():
 for name, quat in poses.items():
  pb = arm.pose.bones[name]; pb.rotation_quaternion = quat
  pb.keyframe_insert(data_path='rotation_quaternion', frame=frame, group=name)
scene.frame_set(1); bpy.context.view_layer.update()
new_hand = {name: (arm.matrix_world @ arm.pose.bones[name].head).copy() for name in ('Hand.Right', 'Hand.Left')}
assert new_hand['Hand.Right'].y > baseline_hand['Hand.Right'].y + .05, 'weapon hand did not move backwards'
assert new_hand['Hand.Left'].z > baseline_hand['Hand.Left'].z + .10, 'guard hand did not rise'
print('GUARD CHECK', 'right-hand y', round(baseline_hand['Hand.Right'].y,3), '->', round(new_hand['Hand.Right'].y,3), 'left-hand z', round(baseline_hand['Hand.Left'].z,3), '->', round(new_hand['Hand.Left'].z,3), flush=True)
import sys
if '--check-only' in sys.argv:
 sys.exit(0)
# Offhand pistol action: keep the equipped mace and initial stance while the
# left hand performs its own four-frame experimental recoil cycle.
scene.frame_set(1);bpy.context.view_layer.update()
base={pb.name:(pb.location.copy(),pb.rotation_quaternion.copy(),pb.scale.copy()) for pb in arm.pose.bones}
for frame, recoil in ((33,0),(34,18),(35,9),(36,0)):
 for name,(loc,quat,scale) in base.items():
  pb=arm.pose.bones[name];pb.location=loc;pb.rotation_quaternion=quat;pb.scale=scale
 bpy.context.view_layer.update()
 if recoil: rotate_pose_bone('Hand.Left','X',recoil)
 for pb in arm.pose.bones:
  for path in ('location','rotation_quaternion','scale'):
   pb.keyframe_insert(data_path=path,frame=frame,group=pb.name)
scene.frame_set(1);bpy.context.view_layer.update()
pistol_steel=material('Pistol casing',(.075,.10,.095),.5)
pistol_trim=material('Pistol brass',(.30,.17,.07),.5)
port=material('Pistol port LEDs',(.04,.5,.36),.1)
bs=port.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.01,.19,.12,1);bs.inputs['Emission Strength'].default_value=.5

def cube_world(lo, hi):
 x0,y0,z0=lo;x1,y1,z1=hi
 v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
 f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 return v,f

def pistol_box(name, center, dimensions, mat, bone, inverse):
 x,y,z=center;dx,dy,dz=(x/2 for x in dimensions)
 verts,faces=cube_world((x-dx,y-dy,z-dz),(x+dx,y+dy,z+dz))
 verts=[tuple(inverse @ Vector(v)) for v in verts]
 weighted_mesh(name,verts,faces,[mat],[0]*len(faces),bone)

def pistol(side):
 name='Hand.'+side;pb=arm.pose.bones[name]
 head=arm.matrix_world@pb.head;tail=arm.matrix_world@pb.tail
 palm=head.lerp(tail,.48)
 body=bpy.data.objects['HumanMale']
 deformation=arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ body.matrix_world
 inv=deformation.inverted()
 x,y,z=palm
 pistol_box(side+' casing',(x,y-.07,z+.018),(.085,.23,.075),pistol_steel,name,inv)
 pistol_box(side+' grip',(x,y+.004,z-.04),(.052,.07,.105),leather,name,inv)
 pistol_box(side+' muzzle',(x,y-.189,z+.018),(.064,.02,.052),pistol_trim,name,inv)
 # Eight sockets are a paired row of tiny illuminated geometry, not decals.
 for a in range(2):
  for b in range(4):
   pistol_box(side+' port '+str(a*4+b),(x+(-.023 if a==0 else .023),y-.145+.038*b,z+.058),(.012,.018,.006),port,name,inv)
 print('PISTOL',side,'wrist',tuple(round(v,3) for v in head),'palm',tuple(round(v,3) for v in palm),flush=True)
pistol('Left')
for direction in range(8):
 platform.rotation_euler.z = base_rotation - math.radians(45 * (direction + 1))
 bpy.context.view_layer.update()
 point=world_to_camera_view(scene,scene.camera,Vector((0,0,0)))
 print('ANCHOR',direction,round(point.x*192,2),round((1-point.y)*192,2),flush=True)
 for column, frame in enumerate(list(range(1, 17)) + list(range(33, 37))):
  scene.frame_set(frame)
  bpy.context.view_layer.update()
  scene.render.filepath=str(OUT / f'd{direction}-f{column:02}.png')
  bpy.ops.render.render(write_still=True)
  print('RENDERED',direction,frame,flush=True)
