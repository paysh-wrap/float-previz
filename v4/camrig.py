import bpy,math
from mathutils import Vector
S=bpy.context.scene; H=bpy.data.objects['HERO']; head=bpy.data.objects['HERO_head']
mk=sorted([(m.frame,m.name) for m in S.timeline_markers if m.name.startswith('CAM_')])
ends=[f for f,_ in mk[1:]]+[696]
# shot style: (distance m, height offset m, side angle deg, lens, target: head/chest)
style={'CAM_01':(2.6,0.3,0,50,'chest'),'CAM_02':(1.6,0.15,20,50,'head'),'CAM_03':(1.0,0.05,-25,50,'head'),
 'CAM_04':(2.2,0.2,15,50,'chest'),'CAM_05':(3.0,0.6,90,35,'pair'),'CAM_06':(1.7,0.1,-30,50,'chest'),
 'CAM_07':(1.2,0.05,20,50,'head'),'CAM_08':(2.4,0.3,0,40,'chest'),'CAM_09':(1.5,0.2,35,45,'head')}
A=bpy.data.objects['COSTAR_A']
for (f0,cn),f1 in zip(mk,ends):
    c=bpy.data.objects[cn]; c.constraints.clear()
    if c.animation_data: c.animation_data_clear()
    shift=c.data.animation_data.action if c.data.animation_data else None
    d,hgt,ang,lens,tg=style[cn]; c.data.lens=lens; c.data.sensor_fit='VERTICAL'
    c.data.dof.use_dof=True; c.data.dof.aperture_fstop=4.0
    for f in range(f0,f1,2):
        S.frame_set(f)
        hp=head.matrix_world.translation.copy()
        tgt=hp if tg=='head' else (hp-Vector((0,0,0.35)) if tg=='chest' else (hp+A.matrix_world.translation+Vector((0,0,0.9)))/2)
        fw=H.matrix_world.to_3x3()@Vector((0,-1,0)); fw.z=0
        if fw.length<1e-3: fw=Vector((0,-1,0))
        fw.normalize(); fw.rotate(__import__('mathutils').Euler((0,0,math.radians(ang+6*math.sin(f/30)))))
        pos=tgt+fw*(d*(1-0.06*(f-f0)/max(1,f1-f0)))+Vector((0,0,hgt))
        c.location=pos; c.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler()
        c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
        c.data.dof.focus_distance=(tgt-pos).length; c.data.dof.keyframe_insert('focus_distance',frame=f)
S.render.motion_blur_shutter=0.3
dm=bpy.data.materials['durag']; b=next(n for n in dm.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for l in list(dm.node_tree.links):
    if l.to_socket==b.inputs['Base Color']: dm.node_tree.links.remove(l)
b.inputs['Base Color'].default_value=(0.05,0.07,0.22,1)
bpy.ops.wm.save_mainfile(); print("INFO",len(mk))
