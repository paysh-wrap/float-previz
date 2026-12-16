import bpy
S=bpy.context.scene; fx=bpy.data.collections['FX']
# drop old masked transitions (lens flash cards + bursts), keep the raft loop flash on CAM_09
off=0
for o in [x for x in fx.all_objects if x is not None]:
    p=getattr(o,"parent",None)
    if p is not None and p.name.startswith('CAM_') and not (o.name.startswith('flash') and p.name=='CAM_09'):
        o.hide_render=True; o.hide_viewport=True; off+=1
        if o.animation_data: o.animation_data_clear()
# whip-pan cuts: outgoing cam slams sideways, incoming lands from the other side, with motion blur
cuts=[(34,'CAM_01','CAM_02'),(122,'CAM_02','CAM_03'),(209,'CAM_03','CAM_04'),(293,'CAM_04','CAM_05'),
      (379,'CAM_05','CAM_06'),(442,'CAM_06','CAM_07'),(528,'CAM_07','CAM_08'),(614,'CAM_08','CAM_09')]
for i,(f,a,b) in enumerate(cuts):
    s=1 if i%2==0 else -1
    ca=bpy.data.objects[a].data; cb=bpy.data.objects[b].data
    for c,keys in ((ca,[(f-5,0),(f-1,1.6*s)]),(cb,[(f,-1.6*s),(f+4,0)])):
        for fr,v in keys: c.shift_x=v; c.keyframe_insert('shift_x',frame=fr)
    for c in (ca,cb):
        for fc in (c.animation_data.action.fcurves if hasattr(c.animation_data.action,'fcurves') else []):
            for k in fc.keyframe_points: k.interpolation='EXPO'; k.easing='EASE_IN' if k.co[1]!=0 and k.co[0]<f else 'EASE_OUT'
S.render.use_motion_blur=True
if hasattr(S.render,'motion_blur_shutter'): S.render.motion_blur_shutter=0.8
bpy.ops.wm.save_mainfile(); print("INFO hidden",off)
