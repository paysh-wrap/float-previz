import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
S=bpy.context.scene; o=bpy.data.objects['Text.004']
def worst():
    lo,hi=1,0
    for f in range(0,34):
        S.frame_set(f); cam=S.camera
        if o.hide_render: continue
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        xs=[w2c(S,cam,ev.matrix_world@v.co).x for v in me.vertices]; ev.to_mesh_clear()
        if xs: lo=min(lo,min(xs)); hi=max(hi,max(xs))
    return lo,hi
for i in range(15):
    lo,hi=worst(); print("INFO",i,round(lo,3),round(hi,3),round(o.scale.x,3))
    if lo>=0.05 and hi<=0.95: break
    o.scale*=0.88
bpy.ops.wm.save_mainfile()
