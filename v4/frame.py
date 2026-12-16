import bpy, math
S=bpy.context.scene; h=bpy.data.objects['HERO']; aim=bpy.data.objects['AIM']
# per-shot framing: vertical view height in metres (CU ~0.55, MCU ~0.9, MS ~1.4)
plan={'CAM_01':1.4,'CAM_02':0.9,'CAM_03':0.55,'CAM_04':0.9,'CAM_05':0.55,'CAM_06':1.4,'CAM_07':0.9,'CAM_08':0.55,'CAM_09':0.9}
mk={m.name:m.frame for m in S.timeline_markers}
head=bpy.data.objects['HERO_head']
out=[]
for cn,vh in plan.items():
    c=bpy.data.objects[cn]; f=mk.get(cn,0)+4; S.frame_set(f)
    tgt=head if vh<=0.6 else aim
    for k in [k for k in c.constraints if k.type in('TRACK_TO','DAMPED_TRACK')]: c.constraints.remove(k)
    t=c.constraints.new('TRACK_TO'); t.target=tgt; t.track_axis='TRACK_NEGATIVE_Z'; t.up_axis='UP_Y'
    d=(c.matrix_world.translation-tgt.matrix_world.translation).length
    cam=c.data; cam.sensor_fit='VERTICAL'
    cam.lens=max(24,min(135,cam.sensor_height*d/vh))
    cam.dof.use_dof=True; cam.dof.focus_object=tgt; cam.dof.aperture_fstop=2.8
    out.append((cn,round(d,1),round(cam.lens)))
print("INFO",out)
bpy.ops.wm.save_mainfile()
