"""Regression for two-handed *paired* one-hand actions, requiring Blender bpy."""
from pathlib import Path
import sys, unittest
import bpy  # initializes Blender's mathutils module
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from andrew_modular_pairs import bake_paired_hands, make_left_reference
base=ROOT/'tools/render_flare_andrew_sword.py';source=base.read_text();marker='\nfor direction in range(8):'
assert source.count(marker)==1
ns={'__name__':'__pair_test__','__file__':str(base)}
exec(compile(source.split(marker)[0],str(base),'exec'),ns)
scene,arm,bpy=ns['scene'],ns['arm'],ns['bpy']
bake_paired_hands(scene,arm,bpy)
make_left_reference(scene,arm,bpy,'Sword tapered blade',ns['weighted_mesh'],ns['steel'])

class PairedPoseTest(unittest.TestCase):
    def test_two_real_animated_hands_and_socket(self):
        right=[];left=[]
        for frame in range(13,17):
            scene.frame_set(frame);bpy.context.view_layer.update()
            right.append(arm.pose.bones['Hand.Right'].matrix.copy())
            left.append(arm.pose.bones['Hand.Left'].matrix.copy())
        for poses in (right,left):
            differences=[(poses[i].translation-poses[0].translation).length for i in range(1,4)]
            self.assertGreater(max(differences),.01,'attack does not move both hands')
        ref=bpy.data.objects['Left reference']
        self.assertEqual(ref.vertex_groups[0].name,'Hand.Left')
        self.assertTrue(any(m.type=='ARMATURE' and m.object==arm for m in ref.modifiers))
        scene.frame_set(1);bpy.context.view_layer.update()
        evaluated=ref.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=evaluated.to_mesh()
        points=[evaluated.matrix_world @ mesh.vertices[i].co for i in (0,1,2,3)]
        origin=sum(points,points[0]*0)/4
        hand=arm.pose.bones['Hand.Left']
        palm=arm.matrix_world @ hand.head.lerp(hand.tail,.48)
        self.assertLess((origin-palm).length,.16,'left socket detached from hand')
        evaluated.to_mesh_clear()

if __name__=='__main__':unittest.main()
