import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
S=bpy.context.scene
m=next(m for m in S.timeline_markers if m.name=='RET_INS_drop'); m.frame=146
cam=bpy.data.objects['CAM_01']; out=[]
for f in (0,10,20,30):
    S.frame_set(f)
    for o in bpy.data.objects:
        if o.type!='FONT' or o.hide_render: continue
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg)
        xs=[w2c(S,cam,ev.matrix_world@v.co).x for v in ev.to_mesh().vertices] or [0.5]; ev.to_mesh_clear()
        w=max(xs)-min(xs); c=(max(xs)+min(xs))/2
        if w>0.05: out.append((o.name,f,round(min(xs),2),round(max(xs),2)))
print("INFO",out[:12])
for name in {n for n,_,a,b in out if a<0.04 or b>0.96}:
    o=bpy.data.objects[name]; o.scale*=0.62
    o.data.align_x='CENTER'
S.frame_set(10)
print("INFO scaled",[n for n,_,a,b in out if a<0.04 or b>0.96])
bpy.ops.wm.save_mainfile()
