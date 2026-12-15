import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
S=bpy.context.scene; o=bpy.data.objects['Text.004']; o.scale=(.62,.62,.62)
a=o.animation_data.action if o.animation_data else None
print("INFO parent",o.parent.name if o.parent else None, [c.type for c in o.constraints])
S.frame_set(0); mw=o.matrix_world.copy()
# freeze caption at its frame-0 world placement relative to camera for frames 0-33 by removing slide keys
if a:
    fcs=list(a.fcurves) if hasattr(a,'fcurves') else [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs: print("INFO fc",fc.data_path,fc.array_index,[tuple(round(x,2) for x in k.co) for k in fc.keyframe_points][:6])
