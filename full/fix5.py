import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
S=bpy.context.scene; o=bpy.data.objects['Text.004']; cam=bpy.data.objects['CAM_01']
o.scale=(.62,.62,.62); S.frame_set(0)
c=o.constraints.new('CHILD_OF'); c.target=cam; c.inverse_matrix=cam.matrix_world.inverted()
c.influence=1; c.keyframe_insert('influence',frame=33); c.influence=0; c.keyframe_insert('influence',frame=34)
c.influence=1; c.keyframe_insert('influence',frame=0)
for kp in o.animation_data.action.fcurves[-1].keyframe_points if hasattr(o.animation_data.action,'fcurves') else []: kp.interpolation='CONSTANT'
lo,hi=1,0
for f in range(0,34,3):
    S.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
    xs=[w2c(S,S.camera,ev.matrix_world@v.co).x for v in me.vertices]; ev.to_mesh_clear(); lo=min(lo,min(xs)); hi=max(hi,max(xs))
print("INFO",round(lo,3),round(hi,3),S.camera.name)
bpy.ops.wm.save_mainfile()
